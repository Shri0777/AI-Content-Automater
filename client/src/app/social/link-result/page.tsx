"use client";

/*
 * Where X, LinkedIn or Facebook send the user back after "Connect"
 * (the backend redirects here with ?platform=&result=&reason=).
 */

import { useSearchParams } from "next/navigation";
import { Suspense } from "react";

import { DrawnCheck, Icon } from "@/components/Icon";
import { Logo } from "@/components/Motion";
import { ButtonLink } from "@/components/ui";

const REASONS: Record<string, string> = {
  link_failed: "The approval link was old or already used. Try connecting again.",
  quota_exceeded: "You have reached your limit of connected accounts.",
  platform_not_ready: "This platform is not set up on this server yet.",
  platform_error: "The platform refused or did not answer. Try again in a moment.",
};

function Result() {
  const params = useSearchParams();
  const platform = params.get("platform") ?? "the platform";
  const result = params.get("result");
  const reason = params.get("reason") ?? "";
  const title =
    result === "linked" ? `Connected to ${platform}` : result === "cancelled" ? "Connection cancelled" : `Could not connect ${platform}`;
  const text =
    result === "linked"
      ? "Your account is ready. Add it to a plan to start posting there."
      : result === "cancelled"
        ? "Nothing was connected."
        : REASONS[reason] ?? "Something went wrong. Try connecting again.";
  const linked = result === "linked";
  const cancelled = result === "cancelled";
  return (
    <div className="page-in">
      <span
        className={`pop flex size-14 items-center justify-center ${linked ? "bg-ok/10 text-ok" : cancelled ? "bg-mist text-body" : "bg-danger/10 text-danger"}`}
      >
        {linked ? <DrawnCheck className="size-7" /> : <Icon name={cancelled ? "close" : "alert"} className="size-7" />}
      </span>
      <h1 className="mt-6 text-headline text-ink">{title}</h1>
      <p className="mt-4 text-lg">{text}</p>
      <ButtonLink href="/app/accounts" icon="arrowLeft" className="mt-8">
        Back to social accounts
      </ButtonLink>
    </div>
  );
}

export default function LinkResultPage() {
  return (
    <main className="mx-auto max-w-xl px-4 py-16 sm:py-24">
      <div className="mb-16 flex items-center gap-2.5 text-lg tracking-tight text-ink">
        <Logo className="size-5" />
        AI Content Automator
      </div>
      <Suspense fallback={null}>
        <Result />
      </Suspense>
    </main>
  );
}
