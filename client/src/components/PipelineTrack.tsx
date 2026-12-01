/*
 * The five stages a post passes through before it reaches you, as one line
 * that fills up. It is real information (where this post is right now): a
 * stage that is done fills ink, and a light moves along the stage that is
 * working now, so a post being made never looks stuck.
 */

import { Icon, type IconName } from "@/components/Icon";
import { PIPELINE, STATUS_LABELS } from "@/lib/format";
import type { PostStatus } from "@/lib/types";

const DONE_AFTER_PIPELINE: PostStatus[] = ["approved", "publishing", "published", "rejected", "expired"];
const STAGE_ICONS: IconName[] = ["news", "pen", "image", "review", "person"];

function stageIndex(status: PostStatus): number {
  if (status === "correcting") return PIPELINE.indexOf("reviewing");
  if (DONE_AFTER_PIPELINE.includes(status)) return PIPELINE.length;
  return PIPELINE.indexOf(status);
}

export function PipelineTrack({ status }: { status: PostStatus }) {
  const reached = stageIndex(status);
  if (reached < 0) return null;
  return (
    <ol className="grid grid-cols-5 gap-1.5" aria-label="Progress of this post">
      {PIPELINE.map((stage, index) => {
        const done = index < reached || (index === reached && stage === "awaiting_approval");
        const current = index === reached && !done;
        return (
          <li key={stage} className="flex flex-col gap-2.5">
            <span className="relative block h-1 overflow-hidden bg-mist">
              {(done || current) && (
                <span
                  key={`${stage}-${done}`}
                  className={`fill absolute inset-0 ${done ? "bg-ink" : "sweep bg-signal/70"}`}
                  style={{ "--delay": `${index * 90}ms` } as React.CSSProperties}
                />
              )}
            </span>
            <span
              className={`flex items-start gap-1.5 text-xs sm:text-sm ${current ? "text-ink" : done ? "text-body" : "text-body/90"}`}
              aria-current={current ? "step" : undefined}
            >
              {current ? (
                <span aria-hidden="true" className="live-dot mt-1.5 hidden size-1.5 text-signal sm:inline-block" data-live="true" />
              ) : (
                <Icon name={done ? "check" : STAGE_ICONS[index]} className={`mt-0.5 hidden size-3.5 sm:block ${done ? "text-ok" : ""}`} />
              )}
              {STATUS_LABELS[stage]}
            </span>
          </li>
        );
      })}
    </ol>
  );
}
