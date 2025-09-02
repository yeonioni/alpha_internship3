import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "시장성 테스트 대시보드",
  description: "캠페인 성과 분석 및 GA/Meta 데이터 통합 대시보드",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ko">
      <body className="antialiased" suppressHydrationWarning={true}>
        {children}
      </body>
    </html>
  );
}
