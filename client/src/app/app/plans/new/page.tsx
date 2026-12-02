"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useToast } from "@/components/Feedback";
import { Icon } from "@/components/Icon";
import { cleanRules, ScheduleEditor } from "@/components/ScheduleEditor";
import { TopicPicker } from "@/components/TopicPicker";
import { areaClass, Button, ButtonLink, Empty, ErrorNote, Field, fieldErrors, Loading, PageHeader, selectClass, SkeletonList } from "@/components/ui";
import { api } from "@/lib/api";
import { useSession } from "@/lib/session";
import type { ScheduleRule, SocialAccount, Topic, TopicCatalogue } from "@/lib/types";

function Choice({ name, value, checked, onChange, title, hint, type = "checkbox" }: { name: string; value: string; checked: boolean; onChange: () => void; title: string; hint?: string; type?: "checkbox" | "radio" }) {
  return (
    <label
      className={`group flex cursor-pointer items-start gap-3.5 border p-4 transition-[background-color,border-color,box-shadow] duration-200 has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-3 has-[:focus-visible]:outline-signal ${
        checked ? "border-ink bg-wash shadow-[inset_3px_0_0_var(--color-signal)]" : "border-ink/15 hover:border-ink/45 hover:bg-wash/60"
      }`}
    >
      <input type={type} name={name} value={value} checked={checked} onChange={onChange} className="peer sr-only" />
      <span
        aria-hidden="true"
        className={`mt-0.5 flex size-5 shrink-0 items-center justify-center border transition-colors duration-200 ${type === "radio" ? "rounded-full" : ""} ${
          checked ? "border-ink bg-ink text-paper" : "border-ink/35 bg-paper group-hover:border-ink"
        }`}
      >
        {checked && (type === "radio" ? <span className="pop size-2 rounded-full bg-paper" /> : <Icon name="check" className="pop size-3.5" strokeWidth={2.5} />)}
      </span>
      <span>
        <span className="block text-ink">{title}</span>
        {hint && <span className="mt-0.5 block text-sm">{hint}</span>}
      </span>
    </label>
  );
}

/** A numbered step of the form; the steps are filled in from top to bottom. */
function Step({ number, title, children, as = "section" }: { number: number; title: string; children: React.ReactNode; as?: "section" | "fieldset" }) {
  const heading = (
    <span className="flex items-center gap-3 text-title text-ink">
      <span aria-hidden="true" className="flex size-8 shrink-0 items-center justify-center bg-ink text-base text-paper tabular-nums">{number}</span>
      {title}
    </span>
  );
  if (as === "fieldset") {
    return (
      <fieldset className="flex flex-col gap-3">
        <legend className="mb-3">{heading}</legend>
        {children}
      </fieldset>
    );
  }
  return (
    <section aria-label={title} className="flex flex-col gap-3">
      <h2 className="mb-1">{heading}</h2>
      {children}
    </section>
  );
}

export default function NewPlanPage() {
  const router = useRouter();
  const toast = useToast();
  const { user } = useSession();
  const [accounts, setAccounts] = useState<SocialAccount[] | null>(null);
  const [catalogue, setCatalogue] = useState<TopicCatalogue | null>(null);
  const [topics, setTopics] = useState<Topic[]>([]);
  const [accountIds, setAccountIds] = useState<string[]>([]);
  const [mode, setMode] = useState<"manual" | "auto">("manual");
  const [artwork, setArtwork] = useState(false);
  const [guides, setGuides] = useState(true);
  const [keywords, setKeywords] = useState(false);
  const [roundups, setRoundups] = useState(false);
  const [replies, setReplies] = useState(false);
  const [colour, setColour] = useState("#0E1634");
  const [theme, setTheme] = useState<"brand" | "paper">("brand");
  const [rules, setRules] = useState<ScheduleRule[]>([]);
  const [error, setError] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.topicCatalogue().then(setCatalogue).catch(setError);
  }, []);

  useEffect(() => {
    api.accounts().then((found) => {
      setAccounts(found);
      setAccountIds(found.filter((account) => account.status === "active").map((account) => account.id));
    }).catch(setError);
  }, []);

  function toggle<T>(list: T[], item: T): T[] {
    return list.includes(item) ? list.filter((current) => current !== item) : [...list, item];
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    setError(null);
    try {
      const plan = await api.createPlan({
        name: String(form.get("name")),
        requirements: String(form.get("requirements")),
        approval_mode: mode,
        ai_artwork_enabled: artwork,
        evergreen_fallback: guides,
        caption_keywords: keywords,
        github_roundups: roundups,
        comment_replies: replies,
        ...(replies && {
          reply_keyword: String(form.get("reply_keyword") ?? "").trim() || "LINK",
          reply_opening: String(form.get("reply_opening") ?? "").trim(),
        }),
        brand_colour: colour.toUpperCase(),
        slide_theme: theme,
        display_handle: String(form.get("display_handle") ?? "").trim(),
        lead_time_minutes: Number(form.get("lead_time_minutes")),
        max_lateness_minutes: Number(form.get("max_lateness_minutes")),
        on_missed_approval: form.get("on_missed_approval") === "hold" ? "hold" : "expire",
        topics,
        account_ids: accountIds,
        schedule_rules: cleanRules(rules),
      });
      toast(`“${plan.name}” is ready`);
      router.push(`/app/plans/${plan.id}`);
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  if (!accounts) return <SkeletonList rows={3} label="Loading" />;

  return (
    <>
      <PageHeader title="New plan" intro="What to post about, where, and when." />
      {accounts.length === 0 ? (
        <div className="mt-8">
          <Empty
            title="Connect an account first"
            icon="accounts"
            action={<ButtonLink href="/app/accounts" trailing="arrowRight">Connect a social account</ButtonLink>}
          >
            <p>A plan needs somewhere to post.</p>
          </Empty>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="mt-10 flex max-w-3xl flex-col gap-12">
          <Step number={1} title="Name and brief">
            <div className="flex flex-col gap-6">
              <Field label="Plan name" name="name" required maxLength={100} placeholder="Weekday tech news" errors={fieldErrors(error, "name")} />
              <label className="flex flex-col gap-1.5">
                <span className="text-sm">What you want (the AI follows this when choosing and writing)</span>
                <textarea name="requirements" rows={3} placeholder="Short, friendly posts for junior developers. No hype." className={areaClass} />
              </label>
            </div>
          </Step>
          <Step number={2} title="Topics">
            {catalogue ? <TopicPicker catalogue={catalogue} topics={topics} onChange={setTopics} /> : <Loading />}
            <div className="mt-6">
              <Choice name="evergreen_fallback" value="on" checked={guides} onChange={() => setGuides(!guides)} title="When no news is worth posting, make a guide instead" hint="News is only posted when it clearly matters to readers. Otherwise a lasting how-to or explainer becomes a guide people save: a list, steps, a reference sheet or a comparison. Off: the post is skipped." />
              <Choice name="github_roundups" value="on" checked={roundups} onChange={() => setRoundups(!roundups)} title="Also make roundups of open-source tools" hint="A list of the topic's most-starred open-source repositories on GitHub, with each one's stars, licence and language, taking turns with guides. Off by default: it reads GitHub's public search." />
              <Choice name="caption_keywords" value="on" checked={keywords} onChange={() => setKeywords(!keywords)} title="End guide captions with a keyword list" hint="The topic and the guide's names in brackets, for Instagram search, as some creators do. Off by default: no one has shown it helps." />
            </div>
          </Step>
          <Step number={3} title="Post to" as="fieldset">
            {accounts.map((account) => (
              <Choice key={account.id} name="accounts" value={account.id} checked={accountIds.includes(account.id)} onChange={() => setAccountIds(toggle(accountIds, account.id))} title={account.display_name} hint={account.status === "active" ? undefined : "Needs reconnecting"} />
            ))}
            <Choice name="comment_replies" value="on" checked={replies} onChange={() => setReplies(!replies)} title="Send the links to people who comment a keyword" hint="The caption asks people to comment a word, and each comment with it gets one private message with the post's links. Works on Facebook Pages now (Instagram once it can be linked). Off by default: platforms may show posts that ask for comments to fewer people, and Meta must approve your app before messages reach people outside it." />
            {replies && (
              <div className="drop-in grid gap-6 sm:grid-cols-2">
                <Field label="Keyword people comment" name="reply_keyword" defaultValue="LINK" maxLength={30} pattern="[A-Za-z0-9]{2,30}" hint="One word, 2 to 30 letters or digits." errors={fieldErrors(error, "reply_keyword")} />
                <Field label="First line of the message (optional)" name="reply_opening" maxLength={200} placeholder="Thanks for asking! Here are the links from the post:" errors={fieldErrors(error, "reply_opening")} />
              </div>
            )}
          </Step>
          <Step number={4} title="Approval" as="fieldset">
            <Choice type="radio" name="mode" value="manual" checked={mode === "manual"} onChange={() => setMode("manual")} title="Ask me before every post" />
            <Choice type="radio" name="mode" value="auto" checked={mode === "auto"} onChange={() => setMode("auto")} title="Post on its own when the check is spotless" hint="Anything less than a clean pass still waits for you." />
          </Step>
          <Step number={5} title="Look" as="fieldset">
            <p className="text-sm">
              Each post is a set of slides: a cover (with the key number when there is one), a few points and a closing slide. A guide shows a reference sheet instead of points.
            </p>
            <label className="flex flex-wrap items-center gap-4 border border-ink/15 p-4">
              <span className="relative size-12 shrink-0 overflow-hidden border border-ink/25 shadow-lift transition-colors" style={{ backgroundColor: colour }}>
                <input type="color" name="brand_colour" value={colour} onChange={(event) => setColour(event.target.value)} className="absolute inset-0 size-full cursor-pointer opacity-0" />
              </span>
              <span>
                <span className="block text-ink">Slide colour <span className="text-sm text-body tabular-nums">{colour.toUpperCase()}</span></span>
                <span className="block text-sm">Text colours are picked from it so they always stay readable.</span>
              </span>
            </label>
            <Choice type="radio" name="slide_theme" value="brand" checked={theme === "brand"} onChange={() => setTheme("brand")} title="Your colour as the background" />
            <Choice type="radio" name="slide_theme" value="paper" checked={theme === "paper"} onChange={() => setTheme("paper")} title="Light paper, your colour for accents" hint="Like a printed page. A very dark colour becomes a warm terracotta so it still stands out." />
            <Field label="Your handle, shown at the top of every slide (optional)" name="display_handle" maxLength={31} pattern="@?[A-Za-z0-9._]{1,30}" placeholder="@yourbrand" errors={fieldErrors(error, "display_handle")} />
            <Choice name="ai_artwork" value="on" checked={artwork} onChange={() => setArtwork(!artwork)} title="Add AI artwork to the cover" hint="Off by default: readers trust posts less when they look AI-made. Needs an image key." />
          </Step>
          <Step number={6} title="When to post">
            <ScheduleEditor rules={rules} onChange={setRules} defaultTimezone={user?.timezone ?? "UTC"} />
          </Step>
          <details className="group border-t border-ink/10">
            <summary className="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3 py-2 text-ink [&::-webkit-details-marker]:hidden">
              Timing details
              <Icon name="chevronDown" className="size-4 transition-transform duration-300 group-open:rotate-180" />
            </summary>
            <div className="drop-in mt-4 grid gap-6 sm:grid-cols-2">
              <Field label="Start making a post (minutes before its time)" name="lead_time_minutes" type="number" min={15} max={1440} defaultValue={60} />
              <Field label="Skip a post this late (minutes)" name="max_lateness_minutes" type="number" min={5} max={240} defaultValue={30} />
              <label className="flex flex-col gap-1.5 text-sm">
                If you have not approved a post by its time
                <select name="on_missed_approval" className={selectClass}>
                  <option value="expire">Drop it (old news loses value)</option>
                  <option value="hold">Keep it and post when I approve</option>
                </select>
              </label>
            </div>
          </details>
          <ErrorNote error={error} />
          <div className="flex flex-wrap items-center gap-4 border-t border-ink/10 pt-6">
            <Button type="submit" busy={busy} disabled={topics.length === 0 || accountIds.length === 0} icon="check">
              Create plan
            </Button>
            {(topics.length === 0 || accountIds.length === 0) && (
              <span className="text-sm">
                {topics.length === 0 ? "Pick at least one topic to continue." : "Choose at least one account to post to."}
              </span>
            )}
          </div>
        </form>
      )}
    </>
  );
}
