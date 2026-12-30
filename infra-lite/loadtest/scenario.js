// k6 부하 시나리오. 시연 때 사용자가 한 흐름을 따라 한다 (AI 가설 생성은 제외).
// 사용: k6 run -e BASE=http://localhost:8080 -e VUS=10 -e DURATION=2m -e MODE=flow -e OUT=results/x.json scenario.js
// MODE: flow(기본 흐름) | write(회원가입만 연속) | backtest(백테스트만 연속)
import http from 'k6/http';
import { check, sleep } from 'k6';
import { Trend, Rate, Counter } from 'k6/metrics';

const BASE = __ENV.BASE || 'http://localhost:8080';
const MODE = __ENV.MODE || 'flow';
const THINK = __ENV.THINK === undefined ? 1 : Number(__ENV.THINK);
const RUN = __ENV.RUN_ID || String(Date.now());

export const options = {
  vus: Number(__ENV.VUS || 10),
  duration: __ENV.DURATION || '2m',
  summaryTrendStats: ['med', 'p(95)', 'max', 'avg', 'count'],
};

const t = {
  page: new Trend('t_page', true),
  static: new Trend('t_static', true),
  signup: new Trend('t_signup', true),
  login: new Trend('t_login', true),
  read: new Trend('t_read', true),
  backtest: new Trend('t_backtest', true),
};
const failed = new Rate('step_failed');
const locked = new Counter('db_locked');
const status5xx = new Counter('status_5xx');

function record(trend, res, okStatus) {
  trend.add(res.timings.duration);
  const ok = res.status === (okStatus || 200);
  failed.add(!ok);
  if (res.status >= 500 || res.status === 0) status5xx.add(1);
  if (res.body && String(res.body).indexOf('database is locked') !== -1) locked.add(1);
  check(res, { ok: () => ok });
  return ok;
}

const json = { headers: { 'Content-Type': 'application/json' } };
const HYP = {
  id: 'k6', nickname: 'k6', used_factors: { returnOnEquity: 0.5, momentum_12_1: 0.5 },
  top_n: 300, top_quantile: 0.1, n_select: 10,
};

function signup() {
  const email = `k6_${RUN}_${__VU}_${__ITER}@loadtest-aiquant.com`;
  const body = JSON.stringify({ email, password: 'k6-password-1234' });
  const res = http.post(`${BASE}/api/auth/signup`, body, json);
  record(t.signup, res);
  return { email, token: res.status === 200 ? res.json('access_token') : null };
}

export default function () {
  if (MODE === 'write') {
    signup();
    if (THINK) sleep(THINK);
    return;
  }
  if (MODE === 'backtest') {
    record(t.backtest, http.post(`${BASE}/api/backtest/run`, JSON.stringify({ hypothesis: HYP, monthly_krw: 100000 }), json));
    if (THINK) sleep(THINK);
    return;
  }

  // 1. 첫 화면과 정적 파일 (새 방문자: 캐시 없음)
  const page = http.get(`${BASE}/`);
  record(t.page, page);
  const assets = [...new Set(String(page.body || '').match(/\/_next\/static\/[^"'\\ ]+\.(?:js|css)/g) || [])];
  if (assets.length) {
    http.batch(assets.map((a) => ['GET', `${BASE}${a}`])).forEach((r) => record(t.static, r));
  }
  sleep(THINK);

  // 2. 화면이 처음 부르는 읽기 API
  record(t.read, http.get(`${BASE}/api/interview/questions`));
  record(t.read, http.get(`${BASE}/api/factor-recs`));
  record(t.read, http.get(`${BASE}/api/data-info`));
  sleep(THINK);

  // 3. 회원가입 → 로그인 → 내 정보 → 내 기록 목록
  const u = signup();
  sleep(THINK);
  if (u.token) {
    const res = http.post(`${BASE}/api/auth/login`, JSON.stringify({ email: u.email, password: 'k6-password-1234' }), json);
    record(t.login, res);
    const auth = { headers: { Authorization: `Bearer ${u.token}` } };
    record(t.read, http.get(`${BASE}/api/auth/me`, auth));
    record(t.read, http.get(`${BASE}/api/tracking`, auth));
  }
  sleep(THINK);
}

export function handleSummary(data) {
  const m = data.metrics;
  const pick = (k) => (m[k] ? m[k].values : null);
  const out = {
    mode: MODE, vus: options.vus, duration: options.duration, think: THINK,
    iterations: pick('iterations'), http_reqs: pick('http_reqs'), http_req_duration: pick('http_req_duration'),
    http_req_failed: pick('http_req_failed'), step_failed: pick('step_failed'),
    db_locked: pick('db_locked'), status_5xx: pick('status_5xx'),
    t_page: pick('t_page'), t_static: pick('t_static'), t_signup: pick('t_signup'),
    t_login: pick('t_login'), t_read: pick('t_read'), t_backtest: pick('t_backtest'),
  };
  const res = { stdout: JSON.stringify(out) + '\n' };
  if (__ENV.OUT) res[__ENV.OUT] = JSON.stringify(out, null, 2);
  return res;
}
