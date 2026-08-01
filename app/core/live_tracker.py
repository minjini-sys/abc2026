"""④ 실시간 추적기 — 사용자가 선택한 알고리즘(가설)을 실제 시장 가격으로 모의 추적한다.

자동매매가 아니다: 실제 매수 주문을 내지 않는다. 추적 시작 시점에 알고리즘이 골랐던
종목과 그때의 가격을 기록해두고, 이후 조회할 때마다 FMP에서 최신 가격을 가져와
"그때부터 실제로 투자했다면 지금 얼마일지"를 계산만 한다.
DB 없이 JSON 파일(app/data/live_tracking/*.json)에 기록을 남긴다 — 이 프로젝트의
다른 데이터 계층(parquet 캐시)과 마찬가지로 파일 기반이다.

한계(정직하게 명시):
  - 실데이터(factors_fmp.parquet, 약 40종목) 유니버스에서만 동작한다. 합성 데이터로는
    실제 시세 조회가 불가능하므로 추적을 시작할 수 없다.
  - 수익률은 진입 후 전체 등락률을 총 납입액에 단순 적용한 근사치다. core/backtest.py의
    적립식(DCA) 계산처럼 월별 실제 납입 시점을 반영한 정밀 복리 계산이 아니다.
  - FMP 무료 티어 호출 한도 내에서 동작하며, 조회 실패 시 마지막으로 기록된 값으로 대체하고
    경고를 남긴다.
"""
import json
import sys
import time
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

import pandas as pd

from .backtest import _composite_scores
from .schema import Hypothesis

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from test_fmp import get  # .env 로드 + apikey 부착 GET 헬퍼 재사용  # noqa: E402

TRACK_DIR = Path(__file__).resolve().parents[1] / "data" / "live_tracking"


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
    warnings: list = field(default_factory=list)


def _fetch_latest_close(symbol: str) -> float | None:
    """해당 종목의 가장 최근 종가. 실패 시 None (예외를 던지지 않음 — 폴백 설계 일관성)."""
    try:
        _, _, r = get("historical-price-eod/full", symbol=symbol)
        if r.status_code != 200:
            return None
        data = r.json()
        if not data:
            return None
        df = pd.DataFrame(data)
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date")
        return float(df.iloc[-1]["close"])
    except Exception:
        return None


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
        "started_at": str(latest_date.date()),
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
    """저장된 추적 기록을 불러와 보유 종목의 최신 가격을 조회하고 현재 상태를 계산한다."""
    path = TRACK_DIR / f"{tracking_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"추적 기록 없음: {tracking_id}")
    record = json.loads(path.read_text(encoding="utf-8"))

    warnings = []
    weighted_return = 0.0
    for symbol, h in record["holdings"].items():
        price = _fetch_latest_close(symbol)
        if price is None:
            warnings.append(f"{symbol}: 최신 가격 조회 실패 — 이전 기록값 사용")
            price = h.get("current_price", h["entry_price"])
        h["current_price"] = price
        stock_return = price / h["entry_price"] - 1.0
        h["return_pct"] = round(stock_return * 100, 2)
        weighted_return += (h["weight_pct"] / 100) * stock_return
        time.sleep(0.15)  # FMP 레이트리밋 여유 (fetch_fmp.py와 동일 관례)

    started = datetime.strptime(record["started_at"], "%Y-%m-%d").date()
    elapsed_days = max(0, (date.today() - started).days)
    elapsed_months = max(1, elapsed_days // 30 + 1)  # 시작월 포함한 대략적 납입 개월 수

    monthly_krw = record["monthly_krw"]
    total_contributed = monthly_krw * elapsed_months
    # 근사치: 진입 후 전체 등락률을 총 납입액에 그대로 적용 (월별 정밀 DCA 복리 아님 — 모듈 docstring 참고)
    estimated_value = total_contributed * (1 + weighted_return)

    record["history"].append({
        "checked_at": datetime.now().isoformat(),
        "portfolio_return_pct": round(weighted_return * 100, 2),
        "estimated_value_krw": round(estimated_value),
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
        warnings=warnings,
    )


def list_trackings() -> list[dict]:
    """저장된 모든 추적 기록의 요약 목록."""
    if not TRACK_DIR.exists():
        return []
    out = []
    for p in sorted(TRACK_DIR.glob("*.json"), reverse=True):
        record = json.loads(p.read_text(encoding="utf-8"))
        out.append({
            "tracking_id": record["tracking_id"],
            "nickname": record["nickname"],
            "started_at": record["started_at"],
        })
    return out
