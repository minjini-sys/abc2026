"use client";

import { useEffect, useState } from "react";
import { HeroSection } from "@/components/hero/hero-section";
import { InterviewScreen } from "@/components/screens/interview-screen";
import { HypothesisCardsScreen } from "@/components/screens/hypothesis-cards-screen";
import { BacktestScreen } from "@/components/screens/backtest-screen";
import { TrackingScreen } from "@/components/screens/tracking-screen";
import { LoadingState } from "@/components/states/loading-state";
import { ErrorState } from "@/components/states/error-state";
import { StepTransition } from "@/components/motion/page-transition";
import { api } from "@/lib/api";
import type { BacktestResponse, Hypothesis, InterviewQuestion, Profile, TrackingStatus } from "@/lib/types";

type Step = "intro" | "interview" | "generating" | "cards" | "backtest_loading" | "backtest" | "tracking";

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

  useEffect(() => {
    api.questions().then(setQuestions).catch(() => setQuestions(null));
  }, []);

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

  async function handleTrack() {
    if (!picked || !profile) return;
    setStep("tracking");
    setTrackingLoading(true);
    setError(null);
    try {
      const { tracking_id } = await api.trackingStart(picked, profile.monthly_amount_krw);
      const status = await api.trackingStatus(tracking_id);
      setTrackingStatus(status);
    } catch {
      setError("실시간 시세를 불러오지 못했어요.");
    } finally {
      setTrackingLoading(false);
    }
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
    <StepTransition stepKey={step}>
      <>
        {step === "intro" && <HeroSection onStart={() => setStep("interview")} />}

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
            onTrack={handleTrack}
            canTrack={backtestResult.data_source === "real"}
          />
        )}

        {step === "tracking" && (
          <TrackingScreen
            status={trackingStatus}
            loading={trackingLoading}
            error={error}
            onBack={() => setStep("backtest")}
            onRetry={handleTrack}
          />
        )}

        {error && step !== "tracking" && (
          <div className="mx-auto max-w-xl px-6 pb-12">
            <ErrorState message={error} />
          </div>
        )}
      </>
    </StepTransition>
  );
}
