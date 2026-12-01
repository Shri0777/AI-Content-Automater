"use client";

/*
 * The signed-in part of the site: an ink sidebar (a drawer behind a menu
 * button on phones), and a guard that sends anyone not signed in to the
 * sign-in page. The badges poll the cheap /me/summary/ endpoint every 30
 * seconds. A white block slides to the page you are on, and each page
 * settles in when you open it.
 */

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { Icon, type IconName } from "@/components/Icon";
import { Logo } from "@/components/Motion";
import { Loading } from "@/components/ui";
import { api } from "@/lib/api";
import { useSession } from "@/lib/session";
import type { Summary } from "@/lib/types";

const NAV: { href: string; label: string; icon: IconName }[] = [
  { href: "/app", label: "Overview", icon: "overview" },
  { href: "/app/posts", label: "Posts", icon: "posts" },
  { href: "/app/plans", label: "Plans", icon: "plans" },
  { href: "/app/accounts", label: "Social accounts", icon: "accounts" },
  { href: "/app/keys", label: "AI keys", icon: "key" },
  { href: "/app/notifications", label: "Notifications", icon: "bell" },
  { href: "/app/settings", label: "Settings", icon: "settings" },
];

function badgeFor(href: string, summary: Summary | null): number {
  if (!summary) return 0;
  if (href === "/app/posts") return summary.posts_awaiting_approval;
  if (href === "/app/notifications") return summary.unread_notifications;
  if (href === "/app/accounts") return summary.accounts_needing_attention;
  return 0;
}

function NavLinks({ summary, onNavigate }: { summary: Summary | null; onNavigate: () => void }) {
  const pathname = usePathname();
  const activeIndex = NAV.findIndex((item) => (item.href === "/app" ? pathname === "/app" : pathname.startsWith(item.href)));
  return (
    <ul className="relative flex flex-col gap-1 px-3">
      {activeIndex >= 0 && (
        <li
          aria-hidden="true"
          className="pointer-events-none absolute inset-x-3 top-0 h-11 bg-paper transition-transform duration-500 ease-out-expo"
          style={{ transform: `translateY(calc(${activeIndex} * 3rem))` }}
        />
      )}
      {NAV.map((item, index) => {
        const active = index === activeIndex;
        const badge = badgeFor(item.href, summary);
        return (
          <li key={item.href} className="relative">
            <Link
              href={item.href}
              onClick={onNavigate}
              aria-current={active ? "page" : undefined}
              className={`group flex h-11 items-center gap-3 px-3 transition-[color,background-color] duration-300 ${
                active ? "text-ink" : "text-paper/75 hover:bg-paper/10 hover:text-paper"
              }`}
            >
              <Icon name={item.icon} className={`size-5 transition-transform duration-300 ${active ? "text-signal" : "group-hover:scale-110"}`} />
              <span className="flex-1">{item.label}</span>
              {badge > 0 && (
                <span key={badge} className={`pop min-w-6 px-1.5 text-center text-sm tabular-nums ${active ? "bg-signal text-paper" : "bg-paper text-ink"}`}>
                  {badge}
                </span>
              )}
            </Link>
          </li>
        );
      })}
    </ul>
  );
}

export default function AppLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { status, user, signOut } = useSession();
  const [summary, setSummary] = useState<Summary | null>(null);
  const [menuOpen, setMenuOpen] = useState(false);
  const menuButton = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (status === "signed-out") router.replace("/login");
  }, [status, router]);

  useEffect(() => {
    if (status !== "signed-in") return;
    const load = () => api.summary().then(setSummary).catch(() => undefined);
    load();
    const timer = setInterval(load, 30000);
    return () => clearInterval(timer);
  }, [status, pathname]);

  // The phone drawer: Escape closes it and gives focus back to the button,
  // and the page behind does not scroll while it is open.
  useEffect(() => {
    if (!menuOpen) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== "Escape") return;
      setMenuOpen(false);
      menuButton.current?.focus();
    };
    document.addEventListener("keydown", onKey);
    document.body.classList.add("max-lg:overflow-hidden");
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.classList.remove("max-lg:overflow-hidden");
    };
  }, [menuOpen]);

  if (status !== "signed-in") {
    return (
      <div className="flex min-h-dvh flex-col items-center justify-center gap-6 p-8">
        <Logo className="size-10 animate-pulse" />
        <Loading label="Checking your session" />
      </div>
    );
  }

  const initial = (user?.email ?? "?").charAt(0).toUpperCase();

  return (
    <div className="min-h-dvh lg:grid lg:grid-cols-[16.5rem_minmax(0,1fr)]">
      <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-[80] focus:bg-paper focus:p-3 focus:text-ink focus:shadow-float">
        Skip to content
      </a>
      <div className="surface-dark sticky top-0 z-40 flex h-16 items-center justify-between bg-ink px-4 text-paper lg:hidden">
        <Link href="/app" className="flex items-center gap-2.5 tracking-tight">
          <Logo onDark className="size-5" />
          AI Content Automator
        </Link>
        <button
          ref={menuButton}
          type="button"
          aria-expanded={menuOpen}
          aria-controls="app-nav"
          onClick={() => setMenuOpen(!menuOpen)}
          className="inline-flex min-h-11 items-center gap-2 border border-paper/40 px-3 transition-colors hover:bg-paper/10"
        >
          <Icon name={menuOpen ? "close" : "menu"} className="size-[1.15rem]" />
          {menuOpen ? "Close" : "Menu"}
        </button>
      </div>
      <aside
        id="app-nav"
        className={`surface-dark bg-ink text-paper lg:sticky lg:top-0 lg:block lg:h-dvh ${
          menuOpen ? "drop-in fixed inset-x-0 top-16 bottom-0 z-40 block overflow-y-auto lg:inset-auto lg:z-auto" : "hidden"
        }`}
      >
        <div className="flex h-full min-h-full flex-col py-6">
          <Link href="/app" className="hidden items-center gap-2.5 px-6 pb-9 text-lg tracking-tight lg:flex">
            <Logo onDark className="size-5" />
            AI Content Automator
          </Link>
          <nav aria-label="Main">
            <NavLinks summary={summary} onNavigate={() => setMenuOpen(false)} />
          </nav>
          <div className="mt-auto pt-8">
            <div aria-hidden="true" className="dither-still h-20 opacity-25 [mask-image:linear-gradient(to_top,black,transparent)]" />
            <div className="flex items-center gap-3 border-t border-paper/15 px-6 pt-5 text-sm">
              <span aria-hidden="true" className="flex size-9 shrink-0 items-center justify-center bg-signal text-base">
                {initial}
              </span>
              <div className="min-w-0 flex-1">
                <p className="truncate" title={user?.email}>
                  {user?.email}
                </p>
                <button
                  type="button"
                  onClick={() => signOut().then(() => router.push("/"))}
                  className="group -ml-0.5 inline-flex min-h-9 items-center gap-1.5 text-paper/70 transition-colors hover:text-paper"
                >
                  <Icon name="signOut" className="size-4 transition-transform duration-200 group-hover:translate-x-0.5" />
                  Sign out
                </button>
              </div>
            </div>
          </div>
        </div>
      </aside>
      <main id="main" className="min-w-0 px-4 py-8 sm:px-8 lg:px-12 lg:py-12">
        <div key={pathname} className="page-in mx-auto max-w-6xl">
          {children}
        </div>
      </main>
    </div>
  );
}
