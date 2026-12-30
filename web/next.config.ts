import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  experimental: {
    // CSS(약 5KB)를 별도 파일 대신 HTML 안에 넣어, 첫 응답 하나로 화면 모양까지 그려지게 한다.
    inlineCss: true,
  },
};

export default nextConfig;
