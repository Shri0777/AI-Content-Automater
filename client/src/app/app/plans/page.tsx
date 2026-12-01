"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { Icon } from "@/components/Icon";
import { ButtonLink, Empty, ErrorNote, PageHeader } from "@/components/ui";
import { api } from "@/lib/api";
import { WEEKDAYS } from "@/lib/format";
import type { Plan, ScheduleRule } from "@/lib/types";

function describeRule(rule: ScheduleRule): string {
  const days = rule.days_of_week.length === 7 ? "Every day" : rule.days_of_week.map((day) => WEEKDAYS[day]).join(", ");
  return `${days} at ${rule.times.join(", ")}`;
}

function PlanCard({ plan }: { plan: Plan }) {
  return (
    <li className="flex">
      <Link
        href={`/app/plans/${plan.id}`}
        className="group flex w-full flex-col border border-ink/12 bg-paper p-6 transition-[border-color,box-shadow,transform] duration-300 ease-out-expo hover:-translate-y-0.5 hover:border-ink/40 hover:shadow-lift"
      >
        <div className="flex items-start justify-between gap-4">
          <span className="text-title text-ink">{plan.name}</span>
          {plan.paused ? (
            <span className="inline-flex shrink-0 items-center gap-1.5 bg-caution/10 px-2.5 py-1 text-sm text-caution">
              <Icon name="pause" className="size-3.5" strokeWidth={2} />
              Paused
            </span>
          ) : (
            <span className="inline-flex shrink-0 items-center gap-2 bg-ok/10 px-2.5 py-1 text-sm text-ok">
              <span aria-hidden="true" className="live-dot size-1.5" data-live="true" />
              Active
            </span>
          )}
        </div>
        <ul className="mt-4 flex flex-wrap gap-1.5" aria-label="Topics">
          {plan.topics.map((topic) => (
            <li key={`${topic.preset}-${topic.name}`} className="bg-wash px-2 py-1 text-sm text-ink">
              {topic.name}
            </li>
          ))}
        </ul>
        <div className="mt-6 flex flex-1 flex-col justify-end gap-2 border-t border-ink/8 pt-4 text-sm">
          <span className="flex items-center gap-2">
            <Icon name={plan.approval_mode === "auto" ? "bolt" : "person"} className="size-4 text-signal" />
            {plan.approval_mode === "auto" ? "Posts on its own when clean" : "Asks you first"}
          </span>
          {plan.schedule_rules.length === 0 ? (
            <span className="flex items-center gap-2 text-body">
              <Icon name="clock" className="size-4" />
              No posting times
            </span>
          ) : (
            plan.schedule_rules.map((rule) => (
              <span key={rule.id} className="flex items-center gap-2">
                <Icon name="clock" className="size-4 text-signal" />
                {describeRule(rule)}
              </span>
            ))
          )}
        </div>
        <span className="mt-5 inline-flex items-center gap-1.5 text-sm text-signal">
          Open plan
          <Icon name="arrowRight" className="lean size-4" />
        </span>
      </Link>
    </li>
  );
}

export default function PlansPage() {
  const [plans, setPlans] = useState<Plan[] | null>(null);
  const [error, setError] = useState<unknown>(null);

  useEffect(() => {
    api.plans().then(setPlans).catch(setError);
  }, []);

  return (
    <>
      <PageHeader
        title="Plans"
        intro="A plan says what to post about, where, and when."
        action={<ButtonLink href="/app/plans/new" icon="plus">New plan</ButtonLink>}
      />
      <div className="mt-8">
        <ErrorNote error={error} />
        {!plans && !error && (
          <div role="status" className="grid gap-4 md:grid-cols-2">
            <span className="sr-only">Loading plans…</span>
            {[0, 1].map((index) => (
              <div key={index} aria-hidden="true" className="skeleton h-60" style={{ animationDelay: `${index * 120}ms` }} />
            ))}
          </div>
        )}
        {plans?.length === 0 && (
          <Empty title="No plans yet" icon="plans" action={<ButtonLink href="/app/plans/new" icon="plus">Create your first plan</ButtonLink>}>
            <p>Create one to choose topics, the accounts to post to, and your posting times.</p>
          </Empty>
        )}
        {plans && plans.length > 0 && (
          <ul className="stagger grid gap-4 md:grid-cols-2">
            {plans.map((plan) => <PlanCard key={plan.id} plan={plan} />)}
          </ul>
        )}
      </div>
    </>
  );
}
