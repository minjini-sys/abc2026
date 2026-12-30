"""results/ 의 k6 요약(JSON)과 docker stats 기록(CSV)을 표로 정리한다.
사용: python summarize.py [results 폴더] > summary.md
"""
import csv, glob, json, os, re, statistics as st, sys

d = sys.argv[1] if len(sys.argv) > 1 else "results"
med = lambda xs: st.median(xs) if xs else None

def cpu_mem(label):
    path = os.path.join(d, label + ".stats.csv")
    peak = {}
    if not os.path.exists(path):
        return peak
    for row in csv.reader(open(path, encoding="utf-8", errors="ignore")):
        if len(row) < 4:
            continue
        name = re.sub(r"^(infra-lite|aiquant)-|-1$", "", row[1])
        try:
            cpu = float(row[2].rstrip("%"))
            m = re.match(r"([\d.]+)(MiB|GiB)", row[3])
            mem = float(m.group(1)) * (1024 if m.group(2) == "GiB" else 1)
        except Exception:
            continue
        p = peak.setdefault(name, {"cpu": [], "mem": 0})
        p["cpu"].append(cpu)
        p["mem"] = max(p["mem"], mem)
    return {k: {"cpu_med": med(v["cpu"]), "cpu_max": max(v["cpu"]), "mem_max": v["mem"]} for k, v in peak.items()}

runs = {}
for f in sorted(glob.glob(os.path.join(d, "*.json"))):
    label = os.path.basename(f)[:-5]
    if label == "smoke":
        continue
    j = json.load(open(f, encoding="utf-8"))
    j["res"] = cpu_mem(label)
    key = re.sub(r"_r\d+$", "", label)
    runs.setdefault(key, []).append(j)

def v(j, metric, stat):
    m = j.get(metric)
    return m.get(stat) if m else None

def agg(js, metric, stat):
    xs = [v(j, metric, stat) for j in js if v(j, metric, stat) is not None]
    return med(xs)

def f(x, n=0):
    return "-" if x is None else f"{x:.{n}f}"

order = lambda k: (k.split("_v")[0], int(k.split("_v")[1]))
print("| 실험 | 사용자 | 횟수 | 요청/초 | 전체 p95(ms) | 화면 p95 | 정적 p95 | 읽기 p95 | 가입 p95 | 로그인 p95 | 백테스트 p95 | 실패율(%) | 5xx | DB 잠김 | api CPU 중앙/최대(%) | web CPU 최대 | api 메모리 최대(MiB) | web 메모리 최대 |")
print("|" + "---|" * 18)
for key in sorted(runs, key=order):
    js = runs[key]
    exp, vus = key.split("_v")
    res = lambda name, s: med([j["res"].get(name, {}).get(s) for j in js if j["res"].get(name, {}).get(s) is not None])
    fail = agg(js, "step_failed", "rate")
    print("| " + " | ".join([
        exp, vus, str(len(js)), f(agg(js, "http_reqs", "rate"), 1), f(agg(js, "http_req_duration", "p(95)")),
        f(agg(js, "t_page", "p(95)")), f(agg(js, "t_static", "p(95)")), f(agg(js, "t_read", "p(95)")),
        f(agg(js, "t_signup", "p(95)")), f(agg(js, "t_login", "p(95)")), f(agg(js, "t_backtest", "p(95)")),
        f(None if fail is None else fail * 100, 2),
        f(sum(v(j, "status_5xx", "count") or 0 for j in js)), f(sum(v(j, "db_locked", "count") or 0 for j in js)),
        f(res("api", "cpu_med")) + " / " + f(res("api", "cpu_max")), f(res("web", "cpu_max")),
        f(res("api", "mem_max")), f(res("web", "mem_max")),
    ]) + " |")
