"""④ 실시간 추적기 — 사용자가 선택한 알고리즘(가설)을 실제 시장 가격으로 모의 추적한다.

자동매매가 아니다: 실제 매수 주문을 내지 않는다. 추적 시작 시점에 알고리즘이 골랐던
종목과 그때의 가격을 기록해두고, 이후 조회할 때마다 FMP에서 최신 가격을 가져와
"그때부터 실제로 투자했다면 지금 얼마일지"를 계산만 한다.
DB 없이 JSON 파일(app/data/live_tracking/*.json)에 기록을 남긴다 — 이 프로젝트의
다른 데이터 계층(parquet 캐시)과 마찬가지로 파일 기반이다.

환율: 추적 대상 종목은 미국 주식(USD)이라, 원/달러 환율 변동을 반영해야 실제 원화
투자 결과에 가깝다. Frankfurter API(무료, 키 불필요)로 진입일 이후 일별 환율을 받아
(1+USD수익률)×(1+환율변동률)-1 로 원화 환산한다 (core/backtest.py와 같은 방식).
환율 조회에 실패하면 USD 가격을 환전 없이 그대로 쓰고 경고를 남긴다 — 조용히 틀린
숫자를 보여주지 않기 위함이다.

한계(정직하게 명시):
  - 실데이터(factors_fmp.parquet, 약 40종목) 유니버스에서만 동작한다. 합성 데이터로는
    실제 시세 조회가 불가능하므로 추적을 시작할 수 없다.
  - 수익률은 진입 후 전체 등락률을 총 납입액에 단순 적용한 근사치다. core/backtest.py의
    적립식(DCA) 계산처럼 월별 실제 납입 시점을 반영한 정밀 복리 계산이 아니다.
  - FMP/Frankfurter 무료 API 호출 한도 내에서 동작하며, 조회 실패 시 마지막으로 기록된
    값(또는 환전 미반영)으로 대체하고 경고를 남긴다.
"""
import json
import sys
import time
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import requests

from .backtest import _composite_scores
from .schema import Hypothesis

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from test_fmp import get  # .env 로드 + apikey 부착 GET 헬퍼 재사용  # noqa: E402

TRACK_DIR = Path(__file__).resolve().parents[1] / "data" / "live_tracking"
FX_BASE_URL = "https://api.frankfurter.app"

# 조회할 때마다 종목별로 FMP를, 매번 Frankfurter를 새로 부르면 느리고(종목당 sleep 0.15초씩
# 누적) 레이트리밋에도 취약하다 — 추적 화면을 자주 열어봐도 실제로 값이 15분 넘게 안 바뀔
# 수 있다는 피드백을 반영해 메모리 캐시(TTL)를 둔다. 배포가 태스크 1개(EFS 파일 기반, 동시
# 쓰기 문제 때문에 desired_count=1 유지 — infra/variables.tf 참고)라 인스턴스 하나짜리
# 딕셔너리 캐시로도 실제로 공유돼서 충분하다. Redis 같은 외부 캐시는 지금 규모엔 과하다.
CACHE_TTL_SECONDS = 15 * 60
_FX_HISTORY_START = "2025-01-01"  # 이 캐시 범위가 실제 추적 시작일보다 항상 앞서 있으면 됨
_price_cache: dict[str, tuple[float, "pd.Series | None"]] = {}
_fx_cache: dict[str, tuple[float, "pd.Series | None"]] = {}


@dataclass
class TrackingStatus:
    tracking_id: str
    nickname: str
    started_at: str
    elapsed_days: int
    monthly_krw: float
    total_contributed: float
    holdings: dict
    portfolio_return_pct: float
    estimated_value_krw: float
    last_updated: str
    return_curve: pd.Series  # 진입일 이후 날짜별 포트폴리오 등락률(%, 환율 반영), 그래프용
    fx_applied: bool = False
    warnings: list = field(default_factory=list)


def _fetch_price_history(symbol: str) -> pd.Series | None:
    """해당 종목의 전체 일별 종가 시계열(날짜 인덱스, USD). 실패 시 None.

    최신가와 히스토리 그래프를 한 번의 호출로 같이 얻으려고 전체 시계열을 받아
    마지막 값을 현재가로도 재사용한다 (호출 수를 늘리지 않기 위함).
    CACHE_TTL_SECONDS 이내 재요청은 캐시를 그대로 돌려주고 FMP를 다시 부르지 않는다.
    """
    now = time.time()
    cached = _price_cache.get(symbol)
    if cached and now - cached[0] < CACHE_TTL_SECONDS:
        return cached[1]
    try:
        _, _, r = get("historical-price-eod/full", symbol=symbol)
        if r.status_code != 200:
            result = None
        else:
            data = r.json()
            if not data:
                result = None
            else:
                df = pd.DataFrame(data)
                df["date"] = pd.to_datetime(df["date"])
                df = df.sort_values("date").set_index("date")
                result = df["close"]
    except Exception:
        result = None
    # 실패(None)했을 때도 캐시해서, API가 계속 안 되는 동안 매 요청마다 재시도로
    # 지연되지 않게 한다 — 다만 실패는 TTL을 짧게 둬서 복구를 빨리 반영한다.
    _price_cache[symbol] = (now if result is not None else now - CACHE_TTL_SECONDS + 60, result)
    return result


def _fetch_fx_history_full() -> pd.Series | None:
    """_FX_HISTORY_START부터 오늘까지 전체 USD/KRW 환율(Frankfurter). TTL 캐시 적용."""
    now = time.time()
    cached = _fx_cache.get("full")
    if cached and now - cached[0] < CACHE_TTL_SECONDS:
        return cached[1]
    try:
        end = datetime.now().strftime("%Y-%m-%d")
        resp = requests.get(f"{FX_BASE_URL}/{_FX_HISTORY_START}..{end}",
                             params={"from": "USD", "to": "KRW"}, timeout=15)
        if resp.status_code != 200:
            result = None
        else:
            rates = resp.json().get("rates", {})
            result = pd.Series({pd.Timestamp(d): v["KRW"] for d, v in rates.items()}).sort_index() if rates else None
    except Exception:
        result = None
    _fx_cache["full"] = (now if result is not None else now - CACHE_TTL_SECONDS + 60, result)
    return result


def _fetch_fx_history(since: date) -> pd.Series | None:
    """진입일 이후 일별 USD/KRW 환율. 내부적으로 캐시된 전체 구간에서 잘라 쓴다."""
    full = _fetch_fx_history_full()
    if full is None:
        return None
    sliced = full[full.index.date >= since]
    return sliced if not sliced.empty else None


def can_track(source: str) -> bool:
    """실시간 추적 가능 여부. 합성 데이터에는 실제 티커가 없어 추적이 불가능하다."""
    return source == "real"


def start_tracking(hyp: Hypothesis, monthly_krw: float, panel: pd.DataFrame, source: str) -> str:
    """현재 시점 데이터로 알고리즘을 한 번 실행해 종목을 뽑고, 진입 가격을 기록한다."""
    if not can_track(source):
        raise ValueError("합성 데이터에서는 실시간 추적을 시작할 수 없습니다 (실데이터 필요)")

    dates = panel.index.get_level_values("date").unique().sort_values()
    latest_date = dates[-1]
    snap = panel.xs(latest_date, level="date")
    snap = snap.nlargest(min(hyp.top_n, len(snap)), "marketCap")
    snap = snap.dropna(subset=list(hyp.used_factors))
    if len(snap) < 1:
        raise ValueError("추적을 시작할 종목이 없습니다 (데이터 부족)")

    scores = _composite_scores(snap, hyp.used_factors)
    k = max(hyp.n_select, int(len(snap) * hyp.top_quantile))
    picked = scores.nlargest(min(k, len(scores)))

    w = picked - picked.min() + 1e-9
    weights = (w / w.sum()).to_dict()

    holdings = {
        symbol: {"weight_pct": round(weight * 100, 2), "entry_price": float(snap.loc[symbol, "close"])}
        for symbol, weight in weights.items()
    }

    tracking_id = f"{hyp.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    record = {
        "tracking_id": tracking_id,
        "hypothesis_id": hyp.id,
        "nickname": hyp.nickname,
        "used_factors": hyp.used_factors,
        "monthly_krw": monthly_krw,
        # latest_date는 월간 패널의 월말 라벨(예: 2026-08-31)이라 실제 오늘 날짜가 아니다 —
        # 여기 그대로 쓰면 미래 날짜가 "추적 시작일"로 기록되어, 환율/시세를 그 이후로
        # 조회할 때 시작일이 종료일(오늘)보다 늦어 API가 빈 결과/404를 준다.
        "started_at": str(date.today()),
        "created_at": datetime.now().isoformat(),
        "holdings": holdings,
        "history": [],  # 매 refresh_tracking 호출마다 스냅샷 1건 추가
    }
    TRACK_DIR.mkdir(parents=True, exist_ok=True)
    (TRACK_DIR / f"{tracking_id}.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return tracking_id


def refresh_tracking(tracking_id: str) -> TrackingStatus:
    """저장된 추적 기록을 불러와 보유 종목의 가격 히스토리 + 환율을 조회하고 현재 상태 + 원화 환산 등락률 곡선을 계산한다."""
    path = TRACK_DIR / f"{tracking_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"추적 기록 없음: {tracking_id}")
    record = json.loads(path.read_text(encoding="utf-8"))
    started = datetime.strptime(record["started_at"], "%Y-%m-%d").date()

    warnings = []
    fx_hist = _fetch_fx_history(started)
    fx_applied = fx_hist is not None and not fx_hist.empty
    fx_entry = float(fx_hist.iloc[0]) if fx_applied else None
    fx_now = float(fx_hist.iloc[-1]) if fx_applied else None
    if not fx_applied:
        warnings.append("환율 조회 실패 — USD 가격을 환전 없이 그대로 사용했습니다 (매수 수량은 계산하지 않았습니다)")

    weighted_return = 0.0
    per_symbol_curves = {}  # symbol -> 진입일 이후 가중 등락률(%, 환율 반영) Series
    for symbol, h in record["holdings"].items():
        hist = _fetch_price_history(symbol)
        if hist is None or hist.empty:
            warnings.append(f"{symbol}: 시세 조회 실패 — 이전 기록값 사용")
            price = h.get("current_price", h["entry_price"])
            stock_return = price / h["entry_price"] - 1.0
        else:
            price = float(hist.iloc[-1])
            since_entry = hist[hist.index.date >= started]
            usd_return_now = price / h["entry_price"] - 1.0
            if fx_applied:
                stock_return = (1 + usd_return_now) * (fx_now / fx_entry) - 1.0
            else:
                stock_return = usd_return_now
            if not since_entry.empty:
                usd_curve = since_entry / h["entry_price"] - 1.0
                if fx_applied:
                    fx_aligned = fx_hist.reindex(since_entry.index, method="ffill").ffill().bfill()
                    combined_curve = (1 + usd_curve) * (fx_aligned / fx_entry) - 1.0
                else:
                    combined_curve = usd_curve
                per_symbol_curves[symbol] = combined_curve * 100 * (h["weight_pct"] / 100)
        h["current_price"] = price
        h["return_pct"] = round(stock_return * 100, 2)
        # 진입 시점 가격·환율 기준 매수 수량 (소수점 매매 가정) — 이후 시세가 올라도 "그때 몇 주 샀을지"는 고정값.
        # 환율을 못 구했으면(fx_applied=False) USD 가격을 원화로 나누는 셈이 되어 자릿수가 완전히
        # 틀어진다(예: $1000짜리 주식을 "1000원"으로 착각) — 그럴 땐 틀린 숫자 대신 None을 준다.
        if fx_applied:
            entry_price_krw = h["entry_price"] * fx_entry
            h["shares"] = round((record["monthly_krw"] * h["weight_pct"] / 100) / entry_price_krw, 4) if entry_price_krw > 0 else None
        else:
            h["shares"] = None
        weighted_return += (h["weight_pct"] / 100) * stock_return
        time.sleep(0.15)  # FMP 레이트리밋 여유 (fetch_fmp.py와 동일 관례)

    # 종목별 가중 등락률 곡선을 날짜 기준으로 합쳐 포트폴리오 전체 등락률 곡선을 만든다.
    # 종목마다 거래일이 살짝 달라질 수 있어 결측은 직전 값으로 채운다(ffill).
    if per_symbol_curves:
        combined = pd.DataFrame(per_symbol_curves).sort_index().ffill().bfill()
        return_curve = combined.sum(axis=1)
    else:
        return_curve = pd.Series(dtype=float)

    elapsed_days = max(0, (date.today() - started).days)
    elapsed_months = max(1, elapsed_days // 30 + 1)  # 시작월 포함한 대략적 납입 개월 수

    monthly_krw = record["monthly_krw"]
    total_contributed = monthly_krw * elapsed_months
    # 근사치: 진입 후 전체 등락률(환율 반영)을 총 납입액에 그대로 적용 (월별 정밀 DCA 복리 아님 — 모듈 docstring 참고)
    estimated_value = total_contributed * (1 + weighted_return)

    record["history"].append({
        "checked_at": datetime.now().isoformat(),
        "portfolio_return_pct": round(weighted_return * 100, 2),
        "estimated_value_krw": round(estimated_value),
        "fx_applied": fx_applied,
    })
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")

    return TrackingStatus(
        tracking_id=tracking_id,
        nickname=record["nickname"],
        started_at=record["started_at"],
        elapsed_days=elapsed_days,
        monthly_krw=monthly_krw,
        total_contributed=total_contributed,
        holdings=record["holdings"],
        portfolio_return_pct=round(weighted_return * 100, 2),
        estimated_value_krw=round(estimated_value),
        last_updated=datetime.now().isoformat(),
        return_curve=return_curve,
        fx_applied=fx_applied,
        warnings=warnings,
    )


def delete_tracking(tracking_id: str) -> None:
    """추적 기록 파일을 삭제한다. 이미 없으면 조용히 넘어간다(멱등)."""
    path = TRACK_DIR / f"{tracking_id}.json"
    path.unlink(missing_ok=True)


def list_trackings() -> list[dict]:
    """저장된 모든 추적 기록의 요약 목록."""
    if not TRACK_DIR.exists():
        return []
    out = []
    for p in sorted(TRACK_DIR.glob("*.json"), reverse=True):
        record = json.loads(p.read_text(encoding="utf-8"))
        started = datetime.strptime(record["started_at"], "%Y-%m-%d").date()
        out.append({
            "tracking_id": record["tracking_id"],
            "nickname": record["nickname"],
            "started_at": record["started_at"],
            "elapsed_days": max(0, (date.today() - started).days),
        })
    return out
