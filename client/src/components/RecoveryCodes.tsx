"use client";

import { useState } from "react";

import { DrawnCheck, Icon } from "@/components/Icon";
import { Button } from "@/components/ui";

/** Shows new recovery codes once, with a way to copy them all. */
export function RecoveryCodes({ codes, onDone, doneLabel }: { codes: string[]; onDone: () => void; doneLabel: string }) {
  const [copied, setCopied] = useState(false);
  const [saved, setSaved] = useState(false);

  async function copyAll() {
    await navigator.clipboard.writeText(codes.join("\n"));
    setCopied(true);
  }

  return (
    <div>
      <p className="flex items-start gap-3 border-l-2 border-caution bg-caution/5 py-3 pr-3 pl-3 text-ink">
        <Icon name="alert" className="mt-0.5 size-5 text-caution" />
        <span>
          These codes reset your password if you forget it. There is no email reset, and they are
          shown only now. Each works once.
        </span>
      </p>
      <ol className="stagger mt-6 grid grid-cols-2 gap-px border border-ink/15 bg-ink/15">
        {codes.map((code) => (
          <li key={code} className="bg-paper px-3 py-3 text-lg tracking-wide text-ink tabular-nums">
            {code}
          </li>
        ))}
      </ol>
      <div className="mt-6 flex flex-wrap items-center gap-3">
        <Button type="button" variant="secondary" onClick={copyAll} icon={copied ? undefined : "copy"}>
          {copied && <DrawnCheck className="size-[1.15rem] text-ok" />}
          {copied ? "Copied" : "Copy all codes"}
        </Button>
        <span aria-live="polite" className="sr-only">
          {copied ? "Codes copied to the clipboard" : ""}
        </span>
      </div>
      <label className={`mt-8 flex cursor-pointer items-start gap-3 border p-4 transition-colors ${saved ? "border-ink bg-wash" : "border-ink/20 hover:border-ink/50"}`}>
        <input
          type="checkbox"
          checked={saved}
          onChange={(event) => setSaved(event.target.checked)}
          className="mt-0.5 size-5 accent-signal"
        />
        <span className="text-ink">I have saved these codes somewhere safe.</span>
      </label>
      <Button type="button" className="mt-6 w-full" disabled={!saved} onClick={onDone} trailing="arrowRight">
        {doneLabel}
      </Button>
    </div>
  );
}
