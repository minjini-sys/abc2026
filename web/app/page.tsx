"use client";

import { useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { HeroSection } from "@/components/hero/hero-section";
import { IntroStory } from "@/components/intro/intro-story";
import { InterviewScreen } from "@/components/screens/interview-screen";
import { AppHeader } from "@/components/layout/app-header";
import { LoadingState } from "@/components/states/loading-state";
import { ErrorState } from "@/components/states/error-state";
import { StepTransition } from "@/components/motion/page-transition";
import { api } from "@/lib/api";
import { clearToken, getToken } from "@/lib/auth";
import type { BacktestResponse, Hypothesis, InterviewQuestion, Profile, TrackingStatus, User } from "@/lib/types";

// 첫 화면(소개·인터뷰)에 필요 없는 화면은 따로 떼어, 그 단계에 들어갈 때 내려받는다.
// 차트 라이브러리(recharts)가 들어 있는 백테스트·추적·대시보드가 첫 화면 JS의 대부분을 차지했다.
const screenLoading = () => (
  <section className="mx-auto min-h-[100svh] max-w-xl px-6 py-12">
    <LoadingState label="화면을 불러오는 중..." />
  </section>
);
const HypothesisCardsScreen = dynamic(
  () => import("@/components/screens/hypothesis-cards-screen").then((m) => m.HypothesisCardsScreen),
  { loading: screenLoading },
);
const BacktestScreen = dynamic(
  () => import("@/components/screens/backtest-screen").then((m) => m.BacktestScreen),
  { loading: screenLoading },
);
const TrackingScreen = dynamic(
  () => import("@/components/screens/tracking-screen").then((m) => m.TrackingScreen),
  { loading: screenLoading },
);
const DashboardScreen = dynamic(
  () => import("@/components/screens/dashboard-screen").then((m) => m.DashboardScreen),
  { loading: screenLoading },
);
const AuthScreen = dynamic(
  () => import("@/components/auth/auth-screen").then((m) => m.AuthScreen),
  { loading: screenLoading },
);

type Step =
  | "intro"
  | "interview"
  | "generating"
  | "cards"
  | "backtest_loading"
  | "backtest"
  | "tracking"
  | "auth"
  | "dashboard";

export default function Home() {
  const [step, setStep] = useState<Step>("intro");
  const [questions, setQuestions] = useState<InterviewQuestion[] | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [hypotheses, setHypotheses] = useState<Hypothesis[]>([]);
  const [warnings, setWarnings] = useState<string[]>([]);
  const [picked, setPicked] = useState<Hypothesis | null>(null);
  const [backtestResult, setBacktestResult] = useState<BacktestResponse | null>(null);
  const [trackingStatus, setTrackingStatus] = useState<TrackingStatus | null>(null);
  const [trackingLoading, setTrackingLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 처음 오는 사용자에게만 4단계 소개(IntroStory)를 보여준다 — localStorage에 표시를 남겨
  // 재방문자는 바로 히어로 화면으로 간다. SSR에서는 localStorage가 없으므로 기본값은
  // "아직 안 봄"으로 두고, 마운트 후 클라이언트에서만 실제 값을 확인해 갱신한다.
  const [introSeen, setIntroSeen] = useState(
    () => typeof window !== "undefined" && localStorage.getItem("aiquantmaker_intro_seen") === "1",
  );
  const [user, setUser] = useState<User | null>(null);
  // 로그인 화면 진입 계기: "이 화면으로 돌아가기"(뒤로가기)와 "로그인 성공 시 이어서 할 동작" 둘 다에 쓴다.
  const [authReturnStep, setAuthReturnStep] = useState<Step>("intro");
  const [authIntent, setAuthIntent] = useState<"track" | null>(null);
  // 추적 화면의 "뒤로"가 백테스트로 갈지 대시보드로 갈지는 어디서 들어왔는지에 따라 다르다.
  const [trackingReturnStep, setTrackingReturnStep] = useState<Step>("backtest");

  useEffect(() => {
    api.questions().then(setQuestions).catch(() => setQuestions(null));

    if (getToken()) {
      api.me().then(setUser).catch(() => clearToken());
    }
  }, []);

  function handleIntroFinish() {
    localStorage.setItem("aiquantmaker_intro_seen", "1");
    setIntroSeen(true);
    setStep("interview");
  }

  async function handleInterviewComplete(p: Profile) {
    setProfile(p);
    setStep("generating");
    setError(null);
    try {
      const res = await api.generate(p);
      setHypotheses(res.hypotheses);
      setWarnings(res.warnings);
      setStep("cards");
    } catch {
      setError("가설을 만드는 데 문제가 생겼어요. 다시 시도해주세요.");
      setStep("interview");
    }
  }

  async function handlePick(h: Hypothesis) {
    if (!profile) return;
    setPicked(h);
    setStep("backtest_loading");
    setError(null);
    try {
      const res = await api.backtest(h, profile.monthly_amount_krw);
      setBacktestResult(res);
      setStep("backtest");
    } catch {
      setError("백테스트 중 문제가 생겼어요. 다시 시도해주세요.");
      setStep("cards");
    }
  }

  async function handleTrack(currentUser?: User) {
    const activeUser = currentUser ?? user;
    if (!picked || !profile) return;
    if (!activeUser) {
      setAuthIntent("track");
      setAuthReturnStep("backtest");
      setStep("auth");
      return;
    }
    setTrackingReturnStep("backtest");
    setStep("tracking");
    setTrackingStatus(null);
    setTrackingLoading(true);
    setError(null);
    try {
      const { tracking_id } = await api.trackingStart(picked, profile.monthly_amount_krw, profile);
      const status = await api.trackingStatus(tracking_id);
      setTrackingStatus(status);
    } catch {
      setError("실시간 시세를 불러오지 못했어요.");
    } finally {
      setTrackingLoading(false);
    }
  }

  async function handleOpenTracking(trackingId: string) {
    setTrackingReturnStep("dashboard");
    setStep("tracking");
    setTrackingStatus(null);
    setTrackingLoading(true);
    setError(null);
    try {
      setTrackingStatus(await api.trackingStatus(trackingId));
    } catch {
      setError("실시간 시세를 불러오지 못했어요.");
    } finally {
      setTrackingLoading(false);
    }
  }

  function handleAuthenticated(u: User) {
    setUser(u);
    if (authIntent === "track") {
      setAuthIntent(null);
      handleTrack(u);
    } else {
      setStep(authReturnStep);
    }
  }

  function handleLogout() {
    clearToken();
    setUser(null);
    setStep("intro");
  }

  function restart() {
    setStep("intro");
    setProfile(null);
    setHypotheses([]);
    setPicked(null);
    setBacktestResult(null);
    setTrackingStatus(null);
  }

  return (
    <>
      {step !== "auth" && (
        <AppHeader
          user={user}
          onLogout={handleLogout}
          onDashboard={() => setStep("dashboard")}
          onLogin={() => {
            setAuthReturnStep(step);
            setStep("auth");
          }}
        />
      )}

      <StepTransition stepKey={step}>
        <>
          {step === "intro" && (
            introSeen
              ? <HeroSection onStart={() => setStep("interview")} />
              : <IntroStory onFinish={handleIntroFinish} />
          )}

          {step === "interview" && (
            <InterviewScreen questions={questions} onComplete={handleInterviewComplete} onBack={() => setStep("intro")} />
          )}

          {step === "generating" && (
            <section className="mx-auto min-h-[100svh] max-w-xl px-6 py-12">
              <LoadingState label="성향에 맞는 투자 가설을 만들고 있어요" />
            </section>
          )}

          {step === "cards" && profile && (
            <HypothesisCardsScreen
              profile={profile}
              hypotheses={hypotheses}
              warnings={warnings}
              onPick={handlePick}
              onBack={() => setStep("interview")}
            />
          )}

          {step === "backtest_loading" && (
            <section className="mx-auto min-h-[100svh] max-w-xl px-6 py-12">
              <LoadingState label="과거 데이터로 검증하는 중..." />
            </section>
          )}

          {step === "backtest" && picked && backtestResult && profile && (
            <BacktestScreen
              hypothesis={picked}
              result={backtestResult}
              monthlyKrw={profile.monthly_amount_krw}
              onBack={() => setStep("cards")}
              onRestart={restart}
              onTrack={() => handleTrack()}
              canTrack={backtestResult.data_source === "real"}
            />
          )}

          {step === "tracking" && (
            <TrackingScreen
              status={trackingStatus}
              loading={trackingLoading}
              error={error}
              onBack={() => setStep(trackingReturnStep)}
              onRetry={() => handleTrack()}
            />
          )}

          {step === "dashboard" && (
            <DashboardScreen onOpenTracking={handleOpenTracking} onStartNew={() => setStep("interview")} />
          )}

          {step === "auth" && (
            <AuthScreen onAuthenticated={handleAuthenticated} onBack={() => setStep(authReturnStep)} />
          )}

          {error && step !== "tracking" && (
            <div className="mx-auto max-w-xl px-6 pb-12">
              <ErrorState message={error} />
            </div>
          )}
        </>
      </StepTransition>
    </>
  );
}
