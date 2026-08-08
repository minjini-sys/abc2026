"""FMP 무료 티어 스모크 테스트 — 최소 호출(3콜)로 접근 가능 범위를 확인한다.

절대 API 키를 stdout에 출력하지 않는다 (마스킹 처리).
"""
import json
import os
from pathlib import Path

import requests

ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
BASE_URL = "https://financialmodelingprep.com/stable"


def load_env():
    """로컬 개발용 .env를 불러온다. 배포 컨테이너에는 .env가 없고(보안상 이미지에
    안 넣음) FMP_API_KEY가 ECS Secrets Manager 주입으로 이미 os.environ에 있으므로,
    파일이 없으면 조용히 넘어간다 — 여기서 죽으면 live_tracker.py의 모든 실시간
    시세 조회가 FileNotFoundError로 통째로 실패한다."""
    if not ENV_PATH.exists():
        return
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def get(path: str, **params):
    load_env()
    key = os.environ["FMP_API_KEY"]
    params["apikey"] = key
    resp = requests.get(f"{BASE_URL}/{path}", params=params, timeout=15)
    masked_url = resp.url.replace(key, "***")
    return resp.status_code, masked_url, resp


def summarize(label: str, status: int, masked_url: str, resp):
    print(f"\n=== {label} ===")
    print(f"URL: {masked_url}")
    print(f"Status: {status}")
    if status != 200:
        print(f"Body: {resp.text[:300]}")
        return None
    try:
        data = resp.json()
    except Exception:
        print("응답이 JSON이 아님:", resp.text[:200])
        return None
    if isinstance(data, dict) and "Error Message" in data:
        print("FMP 오류:", data["Error Message"])
        return None
    if isinstance(data, list):
        print(f"레코드 수: {len(data)}")
        if data:
            print("첫 레코드 키:", list(data[0].keys())[:10])
            print("첫 레코드 샘플:", json.dumps(data[0], ensure_ascii=False)[:300])
    else:
        print("응답 키:", list(data.keys())[:10] if isinstance(data, dict) else type(data))
    return data


if __name__ == "__main__":
    # 1) 프로필 — 기본 접근 확인
    s, u, r = get("profile", symbol="AAPL")
    summarize("company profile (AAPL)", s, u, r)

    # 2) 재무비율 — limit=5로 (무료 티어 한도로 확인됨)
    s, u, r = get("ratios", symbol="AAPL", period="annual", limit=5)
    data = summarize("ratios annual, limit=5 (AAPL)", s, u, r)
    if isinstance(data, list) and data:
        dates = [d.get("date") or d.get("fiscalYear") for d in data]
        print("연도/날짜 범위:", dates[-1], "~", dates[0])

    # 4) 과거 시가총액 — 날짜 지정 없이 기본 범위 확인
    s, u, r = get("historical-market-capitalization", symbol="AAPL")
    data = summarize("market cap (기본 범위, AAPL)", s, u, r)
    if isinstance(data, list) and data:
        dates = [d.get("date") for d in data]
        print("날짜 범위:", min(dates), "~", max(dates), f"({len(dates)}건)")

    # 5) 과거 주가(EOD) — 날짜 지정 없이 기본 범위 확인
    s, u, r = get("historical-price-eod/full", symbol="AAPL")
    data = summarize("historical price EOD (기본 범위, AAPL)", s, u, r)
    if isinstance(data, list) and data:
        dates = [d.get("date") for d in data]
        print("날짜 범위:", min(dates), "~", max(dates), f"({len(dates)}건)")

    # 6) 핵심 지표(key-metrics) — 재무 팩터 소스로 쓸 수 있는지
    s, u, r = get("key-metrics", symbol="AAPL", period="annual", limit=5)
    summarize("key-metrics annual, limit=5 (AAPL)", s, u, r)
