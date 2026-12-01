"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { DrawnCheck, Icon, type IconName } from "@/components/Icon";
import { CountUp } from "@/components/Motion";
import { PostRow } from "@/components/PostRow";
import { ButtonLink, ErrorNote, PageHeader, SectionHeading } from "@/components/ui";
import { api } from "@/lib/api";
import { formatWhen, timeUntil } from "@/lib/format";
import { useSession } from "@/lib/session";
import type { Credential, Plan, Post, PostSlot, SocialAccount } from "@/lib/types";

type Overview = {
  credentials: Credential[];
  accounts: SocialAccount[];
  plans: Plan[];
  waiting: Post[];
  recent: Post[];
  upcoming: (PostSlot & { planName: string })[];
};

async function loadOverview(): Promise<Overview> {
  const [credentials, accounts, plans, waiting, recent] = await Promise.all([
    api.credentials(),
    api.accounts(),
    api.plans(),
    api.posts("awaiting_approval"),
    api.posts(),
  ]);
  const slotLists = await Promise.all(
    plans.filter((plan) => !plan.paused).map(async (plan) => {
      const slots = await api.upcoming(plan.id);
      return slots.map((slot) => ({ ...slot, planName: plan.name }));
    }),
  );
  const upcoming = slotLists
    .flat()
    .sort((a, b) => a.publish_at.localeCompare(b.publish_at))
    .slice(0, 5);
  return { credentials, accounts, plans, waiting: waiting.results, recent: recent.results.slice(0, 5), upcoming };
}

function greeting(timeZone?: string): string {
  const hour = Number(new Intl.DateTimeFormat("en-GB", { hour: "numeric", hourCycle: "h23", timeZone }).format(new Date()));
  if (hour < 5) return "Working late";
  if (hour < 12) return "Good morning";
  if (hour < 18) return "Good afternoon";
  return "Good evening";
}

/** Re-renders every 30 seconds, so countdowns stay right. */
function useNow(): number {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 30000);
    return () => clearInterval(timer);
  }, []);
  return now;
}

/** The one thing that needs you now, in a block of ink at the top. */
function FocusPanel({ overview }: { overview: Overview }) {
  const { user } = useSession();
  const now = useNow();
  const first = overview.waiting[0];
  const next = overview.upcoming[0];
  let body: React.ReactNode;
  if (first) {
    const count = overview.waiting.length;
    body = (
      <>
        <p className="flex items-center gap-2.5 text-paper/80">
          <span className="live-dot text-[#9fb2ff]" data-live="true" />
          Needs you now
        </p>
        <p className="mt-4 text-headline">
          {count === 1 ? "One post is ready to review." : `${count} posts are ready to review.`}
        </p>
        <p className="mt-3 text-paper/75">
          Next up: {first.topic_name ?? "a post"} for {first.plan_name}.
        </p>
        <Link
          href={`/app/posts/${first.id}`}
          className="group mt-7 inline-flex min-h-11 items-center gap-2 bg-paper px-5 text-ink transition-[background-color,color] duration-200 hover:bg-signal hover:text-paper"
        >
          Review it
          <Icon name="arrowRight" className="lean size-[1.15rem]" />
        </Link>
      </>
    );
  } else if (next) {
    body = (
      <>
        <p className="flex items-center gap-2.5 text-paper/80">
          <Icon name="clock" className="size-[1.15rem]" />
          Next post
        </p>
        <p className="mt-4 text-headline tabular-nums">{timeUntil(next.publish_at, now)}</p>
        <p className="mt-3 text-paper/75">
          {next.planName}, {formatWhen(next.publish_at, user?.timezone)}.
        </p>
      </>
    );
  } else {
    body = (
      <>
        <p className="flex items-center gap-2.5 text-paper/80">
          <Icon name="plans" className="size-[1.15rem]" />
          Nothing scheduled
        </p>
        <p className="mt-4 text-headline">Give a plan some posting times.</p>
        <p className="mt-3 text-paper/75">Or open a plan and choose “Make a post now” to see one being made.</p>
        <Link
          href="/app/plans"
          className="group mt-7 inline-flex min-h-11 items-center gap-2 bg-paper px-5 text-ink transition-[background-color,color] duration-200 hover:bg-signal hover:text-paper"
        >
          Open your plans
          <Icon name="arrowRight" className="lean size-[1.15rem]" />
        </Link>
      </>
    );
  }
  return (
    <section aria-label="What needs you now" className="surface-dark relative overflow-hidden bg-ink p-7 text-paper sm:p-9">
      <div aria-hidden="true" className="dither-still absolute top-0 right-0 bottom-0 w-2/5 opacity-30 [mask-image:linear-gradient(to_left,black,transparent)]" />
      <div className="relative max-w-xl">{body}</div>
    </section>
  );
}

function Counter({ href, value, label, icon, highlight = false }: { href: string; value: number; label: string; icon: IconName; highlight?: boolean }) {
  return (
    <Link
      href={href}
      className="group flex items-center justify-between gap-4 bg-paper p-4 transition-colors duration-200 hover:bg-wash sm:p-5"
    >
      <span>
        <span className={`block text-[2rem] leading-none tracking-[-0.04em] sm:text-[2.5rem] ${highlight ? "text-signal" : "text-ink"}`}>
          <CountUp value={value} />
        </span>
        <span className="mt-2 block text-sm leading-tight">{label}</span>
      </span>
      <Icon name={icon} className="hidden size-6 text-ink/30 transition-[color,transform] duration-300 group-hover:-translate-y-0.5 group-hover:text-signal sm:block" />
    </Link>
  );
}

function SetupSteps({ overview }: { overview: Overview }) {
  const kinds = overview.credentials.map((credential) => credential.kind);
  const steps = [
    { done: kinds.includes("text") && kinds.includes("image"), label: "Add your text and image AI keys", href: "/app/keys" },
    { done: overview.accounts.length > 0, label: "Connect a social account", href: "/app/accounts" },
    { done: overview.plans.length > 0, label: "Create a plan: topics, times and where to post", href: "/app/plans/new" },
  ];
  const doneCount = steps.filter((step) => step.done).length;
  if (doneCount === steps.length) return null;
  return (
    <section aria-labelledby="setup" className="border border-ink/12 bg-wash p-6 sm:p-8">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h2 id="setup" className="text-title text-ink">
          Three steps before your first post
        </h2>
        <p className="text-sm tabular-nums">
          {doneCount} of {steps.length} done
        </p>
      </div>
      <div className="mt-4 h-1.5 bg-mist" aria-hidden="true">
        <div className="fill-slow h-full bg-signal" style={{ width: `${(doneCount / steps.length) * 100}%` }} />
      </div>
      <ol className="stagger mt-6 flex flex-col gap-2">
        {steps.map((step, index) => (
          <li key={step.href} className={`flex items-center gap-4 p-4 ${step.done ? "bg-transparent" : "bg-paper"}`}>
            <span
              aria-hidden="true"
              className={`flex size-8 shrink-0 items-center justify-center text-sm tabular-nums ${step.done ? "bg-ok/10 text-ok" : "border border-ink/25 text-ink"}`}
            >
              {step.done ? <DrawnCheck className="size-4" /> : index + 1}
            </span>
            <span id={`setup-step-${index}`} className={`flex-1 ${step.done ? "text-body line-through" : "text-ink"}`}>
              {step.label}
            </span>
            {step.done ? (
              <span className="text-sm text-ok">Done</span>
            ) : (
              <Link
                href={step.href}
                aria-describedby={`setup-step-${index}`}
                className="group inline-flex min-h-11 shrink-0 items-center gap-1.5 px-2 text-signal"
              >
                Start
                <Icon name="arrowRight" className="lean size-4" />
              </Link>
            )}
          </li>
        ))}
      </ol>
    </section>
  );
}

function OverviewSkeleton() {
  return (
    <div className="mt-10 flex flex-col gap-10" aria-hidden="true">
      <div className="skeleton h-56" />
      <div className="grid gap-px sm:grid-cols-3">
        {[0, 1, 2].map((index) => (
          <div key={index} className="skeleton h-28" style={{ animationDelay: `${index * 120}ms` }} />
        ))}
      </div>
    </div>
  );
}

export default function OverviewPage() {
  const { user } = useSession();
  const [overview, setOverview] = useState<Overview | null>(null);
  const [error, setError] = useState<unknown>(null);

  useEffect(() => {
    loadOverview().then(setOverview).catch(setError);
  }, []);

  return (
    <>
      <PageHeader
        eyebrow={greeting(user?.timezone)}
        title="Overview"
        intro="What needs you now, and what is coming up."
        action={<ButtonLink href="/app/plans/new" icon="plus">New plan</ButtonLink>}
      />
      <ErrorNote error={error} />
      {!overview && !error && (
        <>
          <span role="status" className="sr-only">
            Loading…
          </span>
          <OverviewSkeleton />
        </>
      )}
      {overview && (
        <div className="mt-10 flex flex-col gap-12">
          <SetupSteps overview={overview} />
          <div className="grid gap-px bg-ink/12 xl:grid-cols-[minmax(0,1.6fr)_minmax(0,1fr)]">
            <FocusPanel overview={overview} />
            <div className="grid grid-cols-3 gap-px bg-ink/12 xl:grid-cols-1">
              <Counter href="/app/posts" value={overview.waiting.length} label="Waiting for you" icon="person" highlight={overview.waiting.length > 0} />
              <Counter href="/app/plans" value={overview.plans.filter((plan) => !plan.paused).length} label="Active plans" icon="plans" />
              <Counter href="/app/accounts" value={overview.accounts.filter((account) => account.status === "active").length} label="Connected accounts" icon="accounts" />
            </div>
          </div>
          <div className="grid gap-12 xl:grid-cols-2">
            <section aria-labelledby="waiting">
              <SectionHeading id="waiting" icon="person">Waiting for you</SectionHeading>
              {overview.waiting.length === 0 ? (
                <p className="flex items-center gap-2 py-5 text-body/90">
                  <Icon name="check" className="size-4 text-ok" />
                  Nothing needs your approval right now.
                </p>
              ) : (
                <ul className="stagger">{overview.waiting.map((post) => <PostRow key={post.id} post={post} />)}</ul>
              )}
            </section>
            <section aria-labelledby="upcoming">
              <SectionHeading id="upcoming" icon="clock">Coming up</SectionHeading>
              {overview.upcoming.length === 0 ? (
                <p className="py-5">No scheduled posts. Give a plan some posting times to see them here.</p>
              ) : (
                <div className="relative mt-2">
                  <span aria-hidden="true" className="absolute top-6 bottom-6 left-[0.3rem] w-px bg-ink/15" />
                  <ol className="stagger">
                    {overview.upcoming.map((slot, index) => (
                      <li key={slot.id} className="relative flex items-center justify-between gap-4 py-3.5 pl-7">
                        <span
                          aria-hidden="true"
                          className={`absolute top-1/2 left-0 size-2.5 -translate-y-1/2 ${index === 0 ? "bg-signal" : "border border-ink/40 bg-paper"}`}
                        />
                        <span className="text-ink">{slot.planName}</span>
                        <span className="text-right text-sm tabular-nums">{formatWhen(slot.publish_at, user?.timezone)}</span>
                      </li>
                    ))}
                  </ol>
                </div>
              )}
            </section>
          </div>
          <section aria-labelledby="recent">
            <SectionHeading
              id="recent"
              icon="posts"
              action={
                <Link href="/app/posts" className="group inline-flex items-center gap-1.5 text-body transition-colors hover:text-ink">
                  All posts
                  <Icon name="arrowRight" className="lean size-4" />
                </Link>
              }
            >
              Recent posts
            </SectionHeading>
            {overview.recent.length === 0 ? (
              <p className="py-5">No posts yet. Open a plan and choose “Make a post now” to see one being made.</p>
            ) : (
              <ul className="stagger">{overview.recent.map((post) => <PostRow key={post.id} post={post} />)}</ul>
            )}
          </section>
        </div>
      )}
    </>
  );
}
