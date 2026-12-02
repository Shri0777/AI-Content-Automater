import type { Metadata, Viewport } from "next";
import { Inter_Tight } from "next/font/google";

import { FeedbackProvider } from "@/components/Feedback";
import { SessionProvider } from "@/lib/session";

import "./globals.css";

const interTight = Inter_Tight({
  variable: "--font-inter-tight",
  subsets: ["latin"],
  weight: ["400", "500"],
  // No <link rel="preload">: on pages that show only a loading state for a
  // few seconds, Firefox warns the preloaded font "was not used". The font
  // still loads with the stylesheet, and the size-matched fallback keeps
  // the text from jumping when it swaps in.
  preload: false,
});

export const metadata: Metadata = {
  title: "AI Content Automator",
  description:
    "Finds the news on your topics, makes a poster with your own AI models, checks it, and posts it on schedule.",
};

export const viewport: Viewport = {
  themeColor: "#1825aa",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${interTight.variable} h-full`}>
      <body className="min-h-full bg-paper text-body">
        <SessionProvider>
          <FeedbackProvider>{children}</FeedbackProvider>
        </SessionProvider>
      </body>
    </html>
  );
}
