"use client";

/*
 * The landing page's signature: an example post going through the same five
 * stages a real one does. It finds a story, the caption is written, the
 * poster prints row by row (like the pixels of the dither behind it), the
 * check scores it, and it waits for your approval. Then it starts again.
 *
 * It is an illustration, so it is hidden from screen readers (the steps
 * below it say the same in words). It renders the finished post first, so
 * with no script or with "reduce motion" on you see the end state, still.
 */

import { useEffect, useState } from "react";

import { Icon } from "@/components/Icon";
import { prefersReducedMotion } from "@/components/Motion";
import { PIPELINE, STATUS_LABELS } from "@/lib/format";

const LAST = PIPELINE.length - 1;
// How long each stage stays on screen, in milliseconds.
const DURATIONS = [1500, 1500, 2600, 1800, 3600];
const SCORES = [5, 5, 4, 5, 4, 5];

export function PressPoster({ printing = false, headline }: { printing?: boolean; headline: string }) {
  return (
    <div className="relative aspect-[5/4] overflow-hidden rounded-md bg-night">
      <div className={`absolute inset-0 ${printing ? "press-print" : ""}`}>
        <div className="dither-still absolute inset-x-0 top-0 h-3/5 opacity-90" />
        <div className="absolute inset-x-0 top-0 h-3/5 bg-gradient-to-b from-transparent to-night" />
        <div className="absolute inset-x-0 bottom-0 flex flex-col gap-2 p-4">
          <span className="self-start bg-paper/15 px-1.5 py-0.5 text-[0.65rem] text-paper/90">Made with AI</span>
          <p className="text-[1.3rem] leading-[1.02] tracking-[-0.04em] text-paper">{headline}</p>
        </div>
      </div>
      {printing && <span className="press-head absolute inset-x-0 h-0.5 bg-signal shadow-[0_0_12px_2px_rgb(0_71_255/0.8)]" />}
    </div>
  );
}

function Track({ stage }: { stage: number }) {
  return (
    <div className="grid grid-cols-5 gap-1">
      {PIPELINE.map((step, index) => {
        const done = index < stage || stage === LAST;
        const current = index === stage && stage !== LAST;
        return (
          <span key={step} className="relative block h-1 overflow-hidden bg-mist">
            {(done || current) && (
              <span className={`fill absolute inset-0 ${done ? "bg-ink" : "sweep bg-signal/70"}`} />
            )}
          </span>
        );
      })}
    </div>
  );
}

function Card({ stage }: { stage: number }) {
  const label = STATUS_LABELS[PIPELINE[stage]];
  const waiting = stage === LAST;
  return (
    <div className="page-in flex flex-col gap-4 bg-paper p-4 text-body shadow-float sm:p-5">
      <div className="flex items-center justify-between gap-3">
        <span className="flex items-center gap-2 text-sm text-ink">
          <Icon name="news" className="size-4 text-signal" />
          Example post
        </span>
        <span
          key={stage}
          className={`nudge-in inline-flex items-center gap-2 px-2.5 py-1 text-xs whitespace-nowrap ${waiting ? "bg-signal text-paper" : "bg-signal/10 text-signal"}`}
        >
          <span className="live-dot size-1.5" data-live="true" />
          {label}
        </span>
      </div>

      {stage < 2 ? (
        <div className="flex aspect-[5/4] items-center justify-center rounded-md border border-dashed border-ink/20 bg-wash text-ink/30">
          <Icon name="image" className="size-9" strokeWidth={1.25} />
        </div>
      ) : (
        <PressPoster printing={stage === 2} headline="What changed in this week's browser releases" />
      )}

      <div className="flex flex-col gap-2">
        {[100, 92, 64].map((width, index) => (
          <span key={width} className="relative block h-2 bg-mist" style={{ width: `${width}%` }}>
            {stage >= 1 && (
              <span
                className={`absolute inset-0 bg-ink/70 ${stage === 1 ? "fill" : ""}`}
                style={{ "--delay": `${index * 380}ms` } as React.CSSProperties}
              />
            )}
          </span>
        ))}
      </div>

      <div className="flex items-center gap-3 text-xs">
        <span className="flex items-center gap-1.5 text-ink">
          <Icon name="review" className="size-4 text-signal" />
          Check
        </span>
        <span className="grid flex-1 grid-cols-6 gap-1">
          {SCORES.map((score, index) => (
            <span key={index} className="relative block h-2 bg-mist">
              {stage >= 3 && (
                <span
                  className={`absolute inset-y-0 left-0 bg-ok ${stage === 3 ? "fill" : ""}`}
                  style={{ width: `${score * 20}%`, "--delay": `${index * 180}ms` } as React.CSSProperties}
                />
              )}
            </span>
          ))}
        </span>
        <span className={`w-14 text-right text-ink tabular-nums transition-opacity duration-300 ${stage >= 3 ? "opacity-100" : "opacity-0"}`}>
          28 of 30
        </span>
      </div>

      <div className={`flex items-center gap-2 transition-all duration-500 ${waiting ? "translate-y-0 opacity-100" : "translate-y-1 opacity-0"}`}>
        <span className="relative inline-flex min-h-9 items-center gap-1.5 bg-signal px-3 text-sm text-paper">
          {waiting && <span className="absolute inset-0 animate-ping bg-signal/40 [animation-iteration-count:2]" />}
          <Icon name="check" className="relative size-4" />
          <span className="relative">Approve and post</span>
        </span>
        <span className="inline-flex min-h-9 items-center border border-ink/25 px-3 text-sm text-ink">Edit</span>
      </div>

      <Track stage={stage} />
    </div>
  );
}

export function PressPreview({ className = "" }: { className?: string }) {
  const [stage, setStage] = useState(LAST);
  const [cycle, setCycle] = useState(0);

  useEffect(() => {
    if (prefersReducedMotion()) return;
    let timer = 0;
    let current = 0;
    const run = () => {
      setStage(current);
      timer = window.setTimeout(() => {
        if (current === LAST) {
          current = 0;
          setCycle((count) => count + 1);
        } else {
          current += 1;
        }
        run();
      }, DURATIONS[current]);
    };
    // Starts while the card is still fading in, so the switch from the
    // finished post to an empty one is never seen.
    timer = window.setTimeout(run, 60);
    return () => window.clearTimeout(timer);
  }, []);

  return (
    <div aria-hidden="true" className={className}>
      <Card key={cycle} stage={stage} />
    </div>
  );
}

/**
 * Where a post's poster will be. While the post is being made, a print head
 * scans down it, so the wait looks like work rather than a blank box.
 */
export function PressPlaceholder({ working, className = "aspect-square" }: { working: boolean; className?: string }) {
  return (
    <div className={`relative overflow-hidden rounded-lg bg-night ${className}`}>
      <div className="dither-still absolute inset-0 opacity-20" />
      {working && <span aria-hidden="true" className="press-scan absolute inset-x-0 top-0 h-0.5 bg-signal shadow-[0_0_14px_3px_rgb(0_71_255/0.8)]" />}
      <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 p-6 text-center text-paper/80">
        <Icon name="image" className="size-8" strokeWidth={1.25} />
        <span>{working ? "The poster is being made" : "No poster for this post"}</span>
      </div>
    </div>
  );
}
