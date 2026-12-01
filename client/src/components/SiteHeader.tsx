"use client";

/*
 * The public pages' header: the name, and sign-in or the way back into the
 * app. It floats over the hero and turns solid ink once you scroll, so it
 * stays readable over the white sections below.
 */

import Link from "next/link";
import { useEffect, useState } from "react";

import { Icon } from "@/components/Icon";
import { Logo } from "@/components/Motion";
import { useSession } from "@/lib/session";

export function SiteHeader() {
  const { status } = useSession();
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <header
      className={`surface-dark fixed inset-x-0 top-0 z-50 text-paper transition-[background-color,box-shadow,backdrop-filter] duration-300 ${
        scrolled ? "bg-ink/92 shadow-[0_1px_0_rgb(255_255_255/0.08),0_12px_32px_-16px_rgb(14_22_52/0.6)] backdrop-blur-md" : "bg-transparent"
      }`}
    >
      <div className={`flex items-center justify-between px-4 transition-[padding] duration-300 sm:px-8 ${scrolled ? "py-3" : "py-5"}`}>
        <Link href="/" className="flex items-center gap-2.5 whitespace-nowrap tracking-tight sm:text-lg">
          <Logo onDark className="size-5" />
          AI Content Automator
        </Link>
        <nav aria-label="Account" className="flex items-center gap-1 sm:gap-3">
          {status === "signed-in" ? (
            <Link href="/app" className="group inline-flex items-center gap-2 bg-signal px-4 py-2.5 text-paper transition-colors hover:bg-paper hover:text-ink">
              Open the app
              <Icon name="arrowRight" className="lean size-4" />
            </Link>
          ) : (
            <>
              <Link href="/login" className="hidden px-3 py-2.5 underline-offset-4 hover:underline sm:inline-block">
                Sign in
              </Link>
              <Link href="/register" className="whitespace-nowrap bg-signal px-4 py-2.5 text-paper transition-colors hover:bg-paper hover:text-ink">
                Create account
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
