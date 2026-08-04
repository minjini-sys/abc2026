"""FastAPI 백엔드 — app/core/*.py의 기존 로직을 그대로 감싸서 노출한다.

Next.js(web/) 프론트엔드가 호출하는 얇은 레이어일 뿐, 인터뷰·백테스트·팩터랩·
실시간추적 로직은 전부 기존 app/core/*.py를 그대로 재사용한다 (import만, 코드 복제 없음).

실행: uvicorn api.main:app --reload --port 8000  (repo root에서)
"""
import os
import sys
from pathlib import Path
from typing import Literal

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

# app/.env를 프로세스 시작 시점에 로드한다. core.interview의 첫 호출(가설 생성)이
# core.live_tracker보다 먼저 오면 ANTHROPIC_API_KEY가 아직 안 실려 있어 인증에
# 실패하는 문제가 있었다 — live_tracker가 재사용하는 test_fmp.load_env()는 요청이
# 들어와야(지연 로딩) 실행되기 때문. 여기서 한 번 미리 로드해 순서에 상관없게 한다.
_ENV_PATH = APP_DIR / ".env"
if _ENV_PATH.exists():
    for _line in _ENV_PATH.read_text(encoding="utf-8").splitlines():
        if "=" in _line and not _line.startswith("#"):
            _k, _v = _line.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip())

from core.auth import create_access_token, get_current_user, hash_password, verify_password  # noqa: E402
from core.backtest import run_backtest  # noqa: E402
from core.db import get_db, init_db  # noqa: E402
from core.explain import explain_result  # noqa: E402
from core.factor_lab import add_derived_factors  # noqa: E402
from core.interview import INTERVIEW_QUESTIONS, generate_hypotheses, recommend_for_remaining_horizon  # noqa: E402
from core.live_tracker import (  # noqa: E402
    can_track, delete_tracking, list_trackings, refresh_tracking, start_tracking,
)
from core.models import User, UserTracking  # noqa: E402
from core.schema import Hypothesis, parse_hypotheses  # noqa: E402

DATA_DIR = APP_DIR / "data"
REAL_DATA = DATA_DIR / "factors_fmp.parquet"
SYNTHETIC_DATA = DATA_DIR / "factors_synthetic.parquet"
FX_DATA = DATA_DIR / "usdkrw.parquet"
REGIME_DATA = DATA_DIR / "regime.parquet"

# CORS_ORIGINS 환경변수(콤마 구분)로 배포 도메인을 추가할 수 있다 — 로컬 개발 기본값은
# localhost:3000만 허용. ECS 태스크 정의에서 프로덕션 도메인을 주입한다.
_default_origins = "http://localhost:3000"
_cors_origins = [o.strip() for o in os.environ.get("CORS_ORIGINS", _default_origins).split(",") if o.strip()]

app = FastAPI(title="AI 퀀트 메이커 API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()  # users/user_trackings 테이블이 없으면 생성 (SQLite 로컬 개발 / RDS Postgres 배포 둘 다)

_panel_cache: dict[str, tuple[pd.DataFrame, str]] = {}


def get_panel() -> tuple[pd.DataFrame, str]:
    """실데이터(FMP) 우선, 없으면 합성 데이터. 앱 생명주기 동안 1회 로드해 캐시."""
    if "panel" not in _panel_cache:
        if REAL_DATA.exists():
            panel, source = pd.read_parquet(REAL_DATA), "real"
        else:
            panel, source = pd.read_parquet(SYNTHETIC_DATA), "synthetic"
        panel = add_derived_factors(panel)
        _panel_cache["panel"] = (panel, source)
    return _panel_cache["panel"]


def get_fx() -> pd.Series | None:
    return pd.read_parquet(FX_DATA)["usdkrw"] if FX_DATA.exists() else None


def get_regime() -> pd.Series | None:
    return pd.read_parquet(REGIME_DATA)["regime"] if REGIME_DATA.exists() else None


# ── 스키마 ──────────────────────────────────────────────────────

class Profile(BaseModel):
    monthly_amount_krw: int
    target_annual_return_pct: float
    horizon_years: int
    risk_tolerance: Literal["low", "medium", "high"]
    interests: list[str] = []
    is_minor_or_small_account: bool = False


class HypothesisOut(BaseModel):
    id: str
    nickname: str
    hypothesis: str
    intuition: str
    used_factors: dict[str, float]
    factor_names: dict[str, str]
    risk_scenarios: list[str]
    counter_argument: str
    fit: str
    top_n: int
    top_quantile: float
    n_select: int


class GenerateResponse(BaseModel):
    markdown: str
    hypotheses: list[HypothesisOut]
    warnings: list[str]


class HypothesisIn(BaseModel):
    id: str
    nickname: str
    hypothesis: str = ""
    intuition: str = ""
    used_factors: dict[str, float]
    risk_scenarios: list[str] = []
    counter_argument: str = ""
    fit: str = "best_match"
    top_n: int = 300
    top_quantile: float = 0.1
    n_select: int = 10


class BacktestRequest(BaseModel):
    hypothesis: HypothesisIn
    monthly_krw: int = 100_000


class BacktestResponse(BaseModel):
    cagr: float
    mdd: float
    sharpe: float
    ann_vol: float
    dca_contributed: float
    dca_final_value: float
    dca_curve: list[dict]           # [{date, value, contributed}]
    holdings_last: list[dict]        # [{symbol, weight_pct}]
    regime_applied: bool
    recession_months: int
    fx_applied: bool
    data_source: str
    n_symbols: int
    start_date: str
    end_date: str
    explanation: str


class TrackingStartRequest(BaseModel):
    hypothesis: HypothesisIn
    monthly_krw: int = 100_000
    # 원래 인터뷰 프로필 일부 — "지금부터 남은 기간" 재추천 계산용. 없어도 추적 자체는 동작한다
    # (그 경우 남은 기간 추천 정보만 안 나온다).
    horizon_years: int | None = None
    risk_tolerance: Literal["low", "medium", "high"] | None = None
    target_annual_return_pct: float | None = None


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


def _to_hyp(h: HypothesisIn) -> Hypothesis:
    return Hypothesis(**h.model_dump())


def _factor_names(used_factors: dict[str, float]) -> dict[str, str]:
    from core.schema import FACTOR_GLOSSARY
    return {k: FACTOR_GLOSSARY.get(k, (k, 0))[0] for k in used_factors}


# ── 엔드포인트 ──────────────────────────────────────────────────

@app.get("/api/interview/questions")
def get_questions():
    return INTERVIEW_QUESTIONS


# ── 인증 ────────────────────────────────────────────────────────
# 로그아웃은 별도 엔드포인트가 없다 — JWT는 무상태라 클라이언트가 토큰을 버리면 끝이다.

@app.post("/api/auth/signup", response_model=TokenResponse)
def signup(req: SignupRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(400, "이미 가입된 이메일입니다")
    user = User(email=req.email, password_hash=hash_password(req.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenResponse(access_token=create_access_token(user.id), user=UserOut(id=user.id, email=user.email))


@app.post("/api/auth/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(401, "이메일 또는 비밀번호가 올바르지 않습니다")
    return TokenResponse(access_token=create_access_token(user.id), user=UserOut(id=user.id, email=user.email))


@app.get("/api/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return UserOut(id=user.id, email=user.email)


@app.post("/api/interview/generate", response_model=GenerateResponse)
def generate(profile: Profile):
    md, hyps, warnings = generate_hypotheses(profile.model_dump())
    return GenerateResponse(
        markdown=md,
        hypotheses=[
            HypothesisOut(
                id=h.id, nickname=h.nickname, hypothesis=h.hypothesis, intuition=h.intuition,
                used_factors=h.used_factors, factor_names=_factor_names(h.used_factors),
                risk_scenarios=h.risk_scenarios, counter_argument=h.counter_argument, fit=h.fit,
                top_n=h.top_n, top_quantile=h.top_quantile, n_select=h.n_select,
            )
            for h in hyps
        ],
        warnings=warnings,
    )


@app.get("/api/data-info")
def data_info():
    panel, source = get_panel()
    dates = panel.index.get_level_values("date")
    return {
        "source": source,
        "n_symbols": int(panel.index.get_level_values("symbol").nunique()),
        "start": str(dates.min().date()),
        "end": str(dates.max().date()),
    }


@app.get("/api/factor-recs")
def factor_recs():
    import json
    path = DATA_DIR / "factor_recs.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


@app.post("/api/backtest/run", response_model=BacktestResponse)
def backtest(req: BacktestRequest):
    panel, source = get_panel()
    hyp = _to_hyp(req.hypothesis)
    try:
        r = run_backtest(panel, hyp, monthly_krw=req.monthly_krw,
                         fx_series=get_fx(), regime_series=get_regime())
    except ValueError as e:
        raise HTTPException(400, str(e))

    dates = panel.index.get_level_values("date")
    contributed_running = 0.0
    dca_curve = []
    for date, value in r.dca_curve.items():
        contributed_running += req.monthly_krw
        dca_curve.append({"date": str(date.date()), "value": round(value), "contributed": round(contributed_running)})

    explanation = explain_result(hyp, r, req.monthly_krw)

    # 환율(r.holdings_last_fx)을 못 구했으면 USD 가격을 원화인 것처럼 나누게 되어 자릿수가
    # 완전히 틀어진다(예: $1000짜리 주식이 "1000원"으로 계산됨) — 그럴 땐 틀린 숫자 대신 None을 준다.
    holdings_last = []
    for s, w in r.holdings_last.items():
        price_usd = float(r.holdings_last_price_usd.get(s, float("nan")))
        price_krw = price_usd * r.holdings_last_fx if r.holdings_last_fx else None
        alloc_krw = req.monthly_krw * (w / 100)
        shares = alloc_krw / price_krw if price_krw and price_krw > 0 else None
        holdings_last.append({
            "symbol": s, "weight_pct": w,
            "price_krw": round(price_krw, 2) if price_krw is not None and pd.notna(price_krw) else None,
            "shares": round(shares, 4) if shares is not None and pd.notna(shares) else None,
        })

    return BacktestResponse(
        cagr=r.cagr, mdd=r.mdd, sharpe=r.sharpe, ann_vol=r.ann_vol,
        dca_contributed=r.dca_contributed, dca_final_value=r.dca_final_value,
        dca_curve=dca_curve,
        holdings_last=holdings_last,
        regime_applied=r.regime_applied, recession_months=r.recession_months,
        fx_applied=r.fx_applied, data_source=source,
        n_symbols=int(panel.index.get_level_values("symbol").nunique()),
        start_date=str(dates.min().date()), end_date=str(dates.max().date()),
        explanation=explanation,
    )


def _get_owned_tracking(tracking_id: str, user: User, db: Session) -> UserTracking:
    """tracking_id가 존재하지 않거나 다른 사용자 것이면 둘 다 404로 통일한다 —
    존재 여부 자체가 남의 계정 정보를 흘리지 않도록."""
    ut = db.query(UserTracking).filter(UserTracking.tracking_id == tracking_id).first()
    if ut is None or ut.user_id != user.id:
        raise HTTPException(404, "추적 기록을 찾을 수 없습니다")
    return ut


@app.post("/api/tracking/start")
def tracking_start(req: TrackingStartRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    panel, source = get_panel()
    if not can_track(source):
        raise HTTPException(400, "합성 데이터에서는 실시간 추적을 시작할 수 없습니다")
    hyp = _to_hyp(req.hypothesis)
    tracking_id = start_tracking(hyp, req.monthly_krw, panel, source)
    db.add(UserTracking(
        user_id=user.id, tracking_id=tracking_id,
        horizon_years=req.horizon_years, risk_tolerance=req.risk_tolerance,
        target_annual_return_pct=req.target_annual_return_pct,
    ))
    db.commit()
    return {"tracking_id": tracking_id}


@app.get("/api/tracking/{tracking_id}")
def tracking_status(tracking_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ut = _get_owned_tracking(tracking_id, user, db)
    try:
        status = refresh_tracking(tracking_id)
    except FileNotFoundError:
        raise HTTPException(404, "추적 기록을 찾을 수 없습니다")

    # 처음 정한 투자기간이 있으면 "지금부터 남은 기간" 기준 추천을 참고 정보로 얹는다.
    # 실제 보유 종목(status.holdings)은 바꾸지 않는다 — 사용자가 원하면 "알고리즘 변경"으로
    # 직접 새로 시작해야 한다.
    remaining_rec = None
    if ut.horizon_years is not None and ut.risk_tolerance is not None:
        remaining_years = ut.horizon_years - status.elapsed_days / 365.25
        remaining_rec = recommend_for_remaining_horizon(
            ut.risk_tolerance, ut.target_annual_return_pct or 9.0, remaining_years,
        )

    return {
        "tracking_id": status.tracking_id,
        "nickname": status.nickname,
        "started_at": status.started_at,
        "elapsed_days": status.elapsed_days,
        "monthly_krw": status.monthly_krw,
        "total_contributed": status.total_contributed,
        "holdings": status.holdings,
        "portfolio_return_pct": status.portfolio_return_pct,
        "estimated_value_krw": status.estimated_value_krw,
        "fx_applied": status.fx_applied,
        "warnings": status.warnings,
        "return_curve": [{"date": str(d.date()), "value": round(v, 2)} for d, v in status.return_curve.items()],
        "original_horizon_years": ut.horizon_years,
        "remaining_horizon_recommendation": remaining_rec,
    }


@app.delete("/api/tracking/{tracking_id}")
def tracking_delete(tracking_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ut = _get_owned_tracking(tracking_id, user, db)
    delete_tracking(tracking_id)
    db.delete(ut)
    db.commit()
    return {"deleted": tracking_id}


@app.get("/api/tracking")
def tracking_list(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    owned_ids = {ut.tracking_id for ut in db.query(UserTracking).filter(UserTracking.user_id == user.id).all()}
    return [t for t in list_trackings() if t["tracking_id"] in owned_ids]


@app.get("/api/health")
def health():
    return {"status": "ok"}
