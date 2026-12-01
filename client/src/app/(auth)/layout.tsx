"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { DitherField } from "@/components/DitherField";
import { Logo } from "@/components/Motion";

const FIRST_STEPS = [
  "Add a text and an image AI key, or the demo ones",
  "Connect a social account",
  "Make a plan: topics, posting times and where to post",
];

/**
 * Sign-in pages: the form on paper, the dither field beside it on wide
 * screens, with what happens after you sign up laid over it.
 */
export default function AuthLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  return (
    <div className="grid min-h-dvh lg:grid-cols-2">
      <div className="flex flex-col px-4 py-6 sm:px-10">
        <Link href="/" className="flex items-center gap-2.5 self-start text-lg tracking-tight text-ink">
          <Logo className="size-5" />
          AI Content Automator
        </Link>
        <main className="flex flex-1 items-center py-12">
          <div key={pathname} className="page-in w-full max-w-md">
            {children}
          </div>
        </main>
      </div>
      <div className="surface-dark relative hidden overflow-hidden bg-ink text-paper lg:block">
        <DitherField />
        <div className="absolute inset-0 bg-gradient-to-t from-night/90 via-night/30 to-transparent" />
        <div
          className="rise absolute inset-x-10 bottom-10 max-w-md border border-paper/15 bg-night/70 p-7 backdrop-blur-md xl:inset-x-14 xl:bottom-14"
          style={{ "--delay": "250ms" } as React.CSSProperties}
        >
          <p className="text-title">From sign-up to your first post</p>
          <ol className="mt-6 flex flex-col gap-4">
            {FIRST_STEPS.map((step, index) => (
              <li
                key={step}
                className="rise flex items-start gap-4"
                style={{ "--delay": `${450 + index * 140}ms` } as React.CSSProperties}
              >
                <span className="flex size-7 shrink-0 items-center justify-center bg-signal text-sm tabular-nums">{index + 1}</span>
                <span className="pt-0.5 text-paper/85">{step}</span>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </div>
  );
}
