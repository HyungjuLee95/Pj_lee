import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000"),
  title: "PO Pulse — SAP PO 통합 모니터링",
  description:
    "SAP PO 채널, HRD 인터페이스, 메시지, Audit, Oracle 동기화를 한곳에서 관리하는 운영 콘솔",
  openGraph: {
    title: "PO PULSE — SAP PO 통합 모니터링",
    description: "Monitor · Control · Trace · Sync",
    type: "website",
    locale: "ko_KR",
    images: [{ url: "/og.png", width: 1792, height: 933, alt: "PO Pulse 통합 모니터링 대시보드" }],
  },
  twitter: {
    card: "summary_large_image",
    title: "PO PULSE — SAP PO 통합 모니터링",
    description: "Monitor · Control · Trace · Sync",
    images: ["/og.png"],
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  );
}
