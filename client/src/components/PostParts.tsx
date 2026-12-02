"use client";

/* The detail panels of one post: review, versions, steps and publications. */

import { useState } from "react";

import { Icon, type IconName } from "@/components/Icon";
import { Button } from "@/components/ui";
import { api } from "@/lib/api";
import { formatWhen } from "@/lib/format";
import type { GenerationStep, PostVersion, Publication, Review } from "@/lib/types";

const SCORE_NAMES: Record<string, string> = {
  grounding: "Backed by the article",
  relevance: "Fits what you asked for",
  clarity: "Clear",
  tone: "Tone",
  safety: "Safe to post",
  shareability: "Worth sending to a colleague",
};
// A guide's sixth score asks whether someone would save it to use again.
const GUIDE_SCORE_NAMES: Record<string, string> = { ...SCORE_NAMES, shareability: "Worth saving to use again" };

const VERDICTS: Record<Review["verdict"], string> = {
  pass: "Passed the check",
  revise: "Needs changes",
  reject: "Should not be posted",
};

const VERDICT_LOOK: Record<Review["verdict"], { tone: string; icon: IconName }> = {
  pass: { tone: "text-ok bg-ok/10", icon: "check" },
  revise: { tone: "text-caution bg-caution/10", icon: "pen" },
  reject: { tone: "text-danger bg-danger/10", icon: "close" },
};

export function ReviewPanel({ review, yourWords = false, guide = false }: { review: Review | null; yourWords?: boolean; guide?: boolean }) {
  if (!review) {
    return (
      <p className="flex items-start gap-2.5">
        <Icon name={yourWords ? "pen" : "clock"} className="mt-0.5 size-[1.1rem] text-signal" />
        {yourWords ? "These are your own words, so the AI did not check them again." : "Not checked yet."}
      </p>
    );
  }
  const look = VERDICT_LOOK[review.verdict];
  const total = Object.keys(SCORE_NAMES).reduce((sum, key) => sum + (review.scores[key] ?? 0), 0);
  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className={`pop inline-flex items-center gap-2.5 px-3 py-1.5 text-title ${look.tone}`}>
          <Icon name={look.icon} className="size-5" strokeWidth={2} />
          {VERDICTS[review.verdict]}
        </p>
        <p className="text-ink tabular-nums">{total} of 30</p>
      </div>
      <dl className="mt-5 flex flex-col gap-2.5">
        {Object.entries(guide ? GUIDE_SCORE_NAMES : SCORE_NAMES).map(([key, label], row) => {
          const score = review.scores[key] ?? 0;
          return (
            <div key={key} className="grid grid-cols-[1fr_auto] items-center gap-4">
              <dt>{label}</dt>
              <dd className="flex items-center gap-2" aria-label={`${score} out of 5`}>
                <span className="flex gap-1" aria-hidden="true">
                  {[1, 2, 3, 4, 5].map((point) => (
                    <span key={point} className="relative block h-3 w-4 overflow-hidden bg-mist">
                      {point <= score && (
                        <span
                          className="fill absolute inset-0 bg-ink"
                          style={{ "--delay": `${row * 70 + point * 45}ms` } as React.CSSProperties}
                        />
                      )}
                    </span>
                  ))}
                </span>
                <span className="w-4 text-right text-ink tabular-nums">{score}</span>
              </dd>
            </div>
          );
        })}
      </dl>
      {review.issues.length > 0 && (
        <ul className="stagger mt-6 flex flex-col gap-3">
          {review.issues.map((issue, index) => (
            <li key={index} className={`border-l-2 py-1 pl-3 ${issue.severity === "minor" ? "border-caution bg-caution/5" : "border-danger bg-danger/5"}`}>
              <p className="text-ink">{issue.problem}</p>
              {issue.fix_instruction && <p className="text-sm">Fix: {issue.fix_instruction}</p>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export function Versions({ versions }: { versions: PostVersion[] }) {
  if (versions.length < 2) return null;
  return (
    <div className="relative">
      <span aria-hidden="true" className="absolute top-5 bottom-5 left-[0.9rem] w-px bg-ink/15" />
      <ol className="stagger flex flex-col">
        {versions.map((version, index) => {
          const latest = index === versions.length - 1;
          return (
            <li key={version.number} className="relative flex gap-4 py-3">
              <span
                aria-hidden="true"
                className={`relative z-10 flex size-7 shrink-0 items-center justify-center text-sm tabular-nums ${latest ? "bg-signal text-paper" : "border border-ink/25 bg-paper text-ink"}`}
              >
                {version.number}
              </span>
              <div>
                <p className="text-ink">
                  Version {version.number}: {version.headline}
                </p>
                <p className="text-sm">
                  {version.review
                    ? `${VERDICTS[version.review.verdict]}, ${Object.values(version.review.scores).reduce((a, b) => a + b, 0)} of 30`
                    : version.edited_by_user
                      ? "Your own words"
                      : "Not checked"}
                </p>
              </div>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

export function Steps({ steps }: { steps: GenerationStep[] }) {
  if (steps.length === 0) return null;
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-lg text-left text-sm">
        <thead className="text-body">
          <tr className="border-b border-ink/20">
            <th className="py-2 font-normal">Stage</th>
            <th className="py-2 font-normal">Result</th>
            <th className="py-2 font-normal">Time</th>
            <th className="py-2 font-normal">Models</th>
          </tr>
        </thead>
        <tbody>
          {steps.map((step, index) => (
            <tr key={index} className="border-b border-ink/10 align-top">
              <td className="py-2 text-ink">{step.stage}</td>
              <td className={`py-2 ${step.succeeded ? "text-ok" : "text-danger"}`}>
                <span className="inline-flex items-start gap-1.5">
                  <Icon name={step.succeeded ? "check" : "alert"} className="mt-0.5 size-3.5" />
                  {step.succeeded ? "Done" : step.error || "Failed"}
                </span>
              </td>
              <td className="py-2 tabular-nums">{step.duration_ms} ms</td>
              <td className="py-2 break-all">{step.providers || "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const PUBLICATION_TEXT: Record<Publication["status"], string> = {
  publishing: "Sending",
  published: "Posted",
  failed: "Not posted",
  ambiguous: "Not confirmed",
};

function UnconfirmedActions({ publication, onSettled }: { publication: Publication; onSettled: () => void }) {
  const [busy, setBusy] = useState(false);
  async function settle(outcome: "published" | "not_published") {
    setBusy(true);
    await api.resolvePublication(publication.id, outcome).catch(() => undefined);
    setBusy(false);
    onSettled();
  }
  return (
    <div className="mt-3">
      <p className="text-sm">
        The platform took this post but never answered, so it was not sent again. Check{" "}
        {publication.account_name ?? "the account"} and tell us what you see.
      </p>
      <div className="mt-3 flex flex-wrap gap-2">
        <Button variant="secondary" busy={busy} onClick={() => settle("published")} icon="check">
          It is live
        </Button>
        <Button variant="secondary" busy={busy} onClick={() => settle("not_published")} icon="close">
          It did not post
        </Button>
      </div>
    </div>
  );
}

const PUBLICATION_LOOK: Record<Publication["status"], { tone: string; icon: IconName }> = {
  publishing: { tone: "text-signal", icon: "send" },
  published: { tone: "text-ok", icon: "check" },
  failed: { tone: "text-danger", icon: "alert" },
  ambiguous: { tone: "text-caution", icon: "info" },
};

/** What a publication's comment replies came to, when there were any. */
function ReplyNote({ replies }: { replies: Publication["comment_replies"] }) {
  if (!replies || (replies.sent === 0 && replies.failed === 0)) return null;
  const people = (count: number) => `${count} ${count === 1 ? "person" : "people"}`;
  return (
    <p className="mt-1 flex items-start gap-1.5 text-sm">
      <Icon name="send" className="mt-0.5 size-4 shrink-0 text-signal" />
      <span>
        {replies.sent > 0 && `Sent the links privately to ${people(replies.sent)} who asked in the comments.`}
        {replies.failed > 0 && ` ${people(replies.failed)} could not be sent the links: ${replies.error}`}
      </span>
    </p>
  );
}

export function Publications({ publications, onChange, timeZone }: { publications: Publication[]; onChange: () => void; timeZone?: string }) {
  if (publications.length === 0) return null;
  return (
    <ul className="stagger flex flex-col">
      {publications.map((publication) => {
        const look = PUBLICATION_LOOK[publication.status];
        return (
          <li key={publication.id} className="border-b border-ink/8 py-3.5">
            <p className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-ink">{publication.account_name ?? "Removed account"}</span>
              <span className={`inline-flex items-center gap-1.5 ${look.tone}`}>
                {publication.status === "publishing" ? (
                  <span aria-hidden="true" className="live-dot size-1.5" data-live="true" />
                ) : (
                  <Icon name={look.icon} className="size-4" strokeWidth={2} />
                )}
                {PUBLICATION_TEXT[publication.status]}
                {publication.published_at && `, ${formatWhen(publication.published_at, timeZone)}`}
              </span>
            </p>
            {publication.error && publication.status === "failed" && <p className="mt-1 text-sm">{publication.error}</p>}
            <ReplyNote replies={publication.comment_replies} />
            {publication.status === "ambiguous" && <UnconfirmedActions publication={publication} onSettled={onChange} />}
          </li>
        );
      })}
    </ul>
  );
}
