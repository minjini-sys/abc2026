import type { Metadata, Viewport } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI 퀀트 메이커 — 말만 하면 퀀트 전략",
  description: "퀀트 지식이 없어도 대화만으로 투자 전략을 만들고 검증하는 서비스",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f7f8fc" },
    { media: "(prefers-color-scheme: dark)", color: "#05060a" },
  ],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko" className="h-full antialiased">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap"
          rel="stylesheet"
        />
        <link
          href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css"
          rel="stylesheet"
        />
      </head>
      <body className="min-h-full flex flex-col">
        <div className="relative flex-1 overflow-x-hidden">
          {/* 은은한 배경 깊이감 — 블롭 1~2개, 낮은 opacity, 큰 blur */}
          <div
            aria-hidden
            className="pointer-events-none fixed -top-40 -right-32 h-[60vw] w-[60vw] max-h-[560px] max-w-[560px] rounded-full opacity-40 blur-[100px]"
            style={{ background: "radial-gradient(circle, var(--primary), transparent 70%)" }}
          />
          <div
            aria-hidden
            className="pointer-events-none fixed -bottom-40 -left-32 h-[50vw] w-[50vw] max-h-[480px] max-w-[480px] rounded-full opacity-30 blur-[110px]"
            style={{ background: "radial-gradient(circle, var(--accent), transparent 70%)" }}
          />
          <main className="relative z-10">{children}</main>
        </div>
      </body>
    </html>
  );
}
