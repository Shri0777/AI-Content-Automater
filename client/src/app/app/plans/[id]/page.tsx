"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import { useConfirm, useToast } from "@/components/Feedback";
import { Icon } from "@/components/Icon";
import { cleanRules, ScheduleEditor } from "@/components/ScheduleEditor";
import { BackLink, Button, ErrorNote, PageHeader, Panel, SavedNote, SectionHeading, SkeletonList } from "@/components/ui";
import { api } from "@/lib/api";
import { formatWhen } from "@/lib/format";
import { useSession } from "@/lib/session";
import type { Plan, PostSlot, ScheduleRule } from "@/lib/types";

function ScheduleSection({ plan, onSaved }: { plan: Plan; onSaved: (plan: Plan) => void }) {
  const { user } = useSession();
  const [rules, setRules] = useState<ScheduleRule[]>(plan.schedule_rules);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [saved, setSaved] = useState(false);

  async function save() {
    setBusy(true);
    setError(null);
    try {
      onSaved(await api.replaceSchedule(plan.id, cleanRules(rules)));
      setSaved(true);
    } catch (caught) {
      setError(caught);
    }
    setBusy(false);
  }

  return (
    <section aria-labelledby="schedule">
      <SectionHeading id="schedule" icon="clock" className="mb-5">When to post</SectionHeading>
      <ScheduleEditor rules={rules} onChange={(changed) => { setRules(changed); setSaved(false); }} defaultTimezone={user?.timezone ?? "UTC"} />
      <div className="mt-4 flex items-center gap-4">
        <Button busy={busy} onClick={save} icon="check">Save posting times</Button>
        <SavedNote show={saved} />
      </div>
      <div className="mt-3"><ErrorNote error={error} /></div>
    </section>
  );
}

function Actions({ plan, onChange }: { plan: Plan; onChange: (plan: Plan) => void }) {
  const router = useRouter();
  const confirm = useConfirm();
  const toast = useToast();
  const [busy, setBusy] = useState("");
  const [error, setError] = useState<unknown>(null);

  async function run(name: string, action: () => Promise<void>) {
    setBusy(name);
    setError(null);
    try {
      await action();
    } catch (caught) {
      setError(caught);
    }
    setBusy("");
  }

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap gap-2">
        <Button busy={busy === "now"} disabled={plan.paused} icon="bolt" onClick={() => run("now", async () => { const post = await api.generateNow(plan.id); router.push(`/app/posts/${post.id}`); })}>
          Make a post now
        </Button>
        <Button
          variant="secondary"
          busy={busy === "pause"}
          icon={plan.paused ? "play" : "pause"}
          onClick={() =>
            run("pause", async () => {
              const updated = plan.paused ? await api.resumePlan(plan.id) : await api.pausePlan(plan.id);
              onChange(updated);
              toast(updated.paused ? "Plan paused" : "Plan resumed");
            })
          }
        >
          {plan.paused ? "Resume plan" : "Pause plan"}
        </Button>
        <Button
          variant="danger"
          busy={busy === "delete"}
          icon="trash"
          onClick={async () => {
            const yes = await confirm({
              title: `Delete “${plan.name}”?`,
              body: "Every post made for this plan is deleted with it. This cannot be undone.",
              confirmLabel: "Delete plan",
              danger: true,
            });
            if (yes) {
              run("delete", async () => {
                await api.deletePlan(plan.id);
                toast("Plan deleted");
                router.push("/app/plans");
              });
            }
          }}
        >
          Delete plan
        </Button>
      </div>
      <ErrorNote error={error} />
    </div>
  );
}

export default function PlanPage() {
  const { id } = useParams<{ id: string }>();
  const { user } = useSession();
  const [plan, setPlan] = useState<Plan | null>(null);
  const [slots, setSlots] = useState<PostSlot[]>([]);
  const [error, setError] = useState<unknown>(null);

  const load = useCallback(() => {
    api.plan(id).then(setPlan).catch(setError);
    api.upcoming(id).then(setSlots).catch(() => setSlots([]));
  }, [id]);

  useEffect(load, [load]);

  function changed(updated: Plan) {
    setPlan(updated);
    api.upcoming(updated.id).then(setSlots).catch(() => setSlots([]));
  }

  if (error) return <ErrorNote error={error} />;
  if (!plan) return <SkeletonList rows={4} label="Loading the plan" />;

  return (
    <>
      <BackLink href="/app/plans">All plans</BackLink>
      <div className="mt-4">
        <PageHeader
          eyebrow={
            plan.paused ? (
              <span className="inline-flex items-center gap-1.5 text-caution">
                <Icon name="pause" className="size-3.5" strokeWidth={2} />
                Paused
              </span>
            ) : (
              <span className="inline-flex items-center gap-2 text-ok">
                <span aria-hidden="true" className="live-dot size-1.5" data-live="true" />
                Active
              </span>
            )
          }
          title={plan.name}
          intro={plan.requirements || undefined}
        />
      </div>
      <div className="mt-8"><Actions plan={plan} onChange={changed} /></div>
      {plan.paused && (
        <p className="nudge-in mt-6 flex items-start gap-2.5 border-l-2 border-caution bg-caution/5 py-2.5 pr-3 pl-3 text-caution">
          <Icon name="pause" className="mt-0.5 size-4" strokeWidth={2} />
          This plan is paused: no posts are made until you resume it.
        </p>
      )}
      <div className="mt-12 grid gap-12 xl:grid-cols-[1fr_22rem]">
        <ScheduleSection plan={plan} onSaved={changed} />
        <div className="flex flex-col gap-10">
          <section aria-labelledby="next">
            <SectionHeading id="next" icon="plans">Next posts</SectionHeading>
            {slots.length === 0 ? (
              <p className="py-4">Nothing scheduled.</p>
            ) : (
              <div className="relative mt-2">
                <span aria-hidden="true" className="absolute top-5 bottom-5 left-[0.3rem] w-px bg-ink/15" />
                <ul className="stagger">
                  {slots.slice(0, 8).map((slot, index) => (
                    <li key={slot.id} className="relative flex items-center justify-between py-2.5 pl-7 tabular-nums">
                      <span
                        aria-hidden="true"
                        className={`absolute top-1/2 left-0 size-2.5 -translate-y-1/2 ${index === 0 ? "bg-signal" : "border border-ink/40 bg-paper"}`}
                      />
                      <span className="text-ink">{formatWhen(slot.publish_at, user?.timezone)}</span>
                      {slot.post && (
                        <Link href={`/app/posts/${slot.post}`} className="group inline-flex items-center gap-1 text-signal">
                          Open
                          <Icon name="arrowRight" className="lean size-3.5" />
                        </Link>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </section>
          <Panel as="section" aria-labelledby="details" className="bg-wash">
            <h2 id="details" className="flex items-center gap-2.5 text-title text-ink">
              <Icon name="settings" className="size-5 text-signal" />
              Details
            </h2>
            <dl className="mt-5 grid grid-cols-[auto_1fr] gap-x-5 gap-y-3">
              <dt>Topics</dt>
              <dd className="text-ink">{plan.topics.map((topic) => topic.name).join(", ")}</dd>
              <dt>Posts to</dt>
              <dd className="text-ink">{plan.accounts.map((account) => account.display_name).join(", ") || "No accounts"}</dd>
              <dt>Approval</dt>
              <dd className="text-ink">{plan.approval_mode === "auto" ? `On its own when clean (score ${plan.auto_post_min_score}+ of 30)` : "Asks you first"}</dd>
              <dt>Made</dt>
              <dd className="text-ink">{plan.lead_time_minutes} min before its time</dd>
              <dt>AI label</dt>
              <dd className="text-ink">{plan.ai_label_enabled ? `“${plan.ai_label_text}”` : "Off"}</dd>
              <dt>No good news</dt>
              <dd className="text-ink">{plan.evergreen_fallback ? "Makes a lasting guide instead" : "Skips the post"}</dd>
              <dt>Roundups</dt>
              <dd className="text-ink">{plan.github_roundups ? "Open-source tools from GitHub, taking turns with guides" : "Off"}</dd>
              <dt>Comment replies</dt>
              <dd className="text-ink">{plan.comment_replies ? `Sends the links to anyone who comments “${plan.reply_keyword}”` : "Off"}</dd>
              <dt>Guide captions</dt>
              <dd className="text-ink">{plan.caption_keywords ? "End with a keyword list" : "No keyword list"}</dd>
              <dt>Cover</dt>
              <dd className="text-ink">{plan.ai_artwork_enabled ? "AI artwork above the headline" : "Plain type, no AI image"}</dd>
              <dt>Look</dt>
              <dd className="text-ink">{plan.slide_theme === "paper" ? "Light paper, your colour for accents" : "Your colour as the background"}{plan.display_handle ? `, signed ${plan.display_handle}` : ""}</dd>
              <dt>Colour</dt>
              <dd className="flex items-center gap-2 text-ink">
                <span className="inline-block size-5 border border-ink/30 shadow-lift" style={{ backgroundColor: plan.brand_colour }} aria-hidden="true" />
                {plan.brand_colour}
              </dd>
            </dl>
          </Panel>
        </div>
      </div>
    </>
  );
}
