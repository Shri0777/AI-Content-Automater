"use client";

import { useEffect, useMemo, useState } from "react";

import { RecoveryCodes } from "@/components/RecoveryCodes";
import { Icon } from "@/components/Icon";
import { Button, ErrorNote, Field, PageHeader, Panel, SavedNote, selectClass, SkeletonList } from "@/components/ui";
import { api } from "@/lib/api";
import { useSession } from "@/lib/session";
import type { LimitUsage } from "@/lib/types";

function TimezoneSetting() {
  const { user } = useSession();
  const zones = useMemo(() => (typeof Intl.supportedValuesOf === "function" ? Intl.supportedValuesOf("timeZone") : ["UTC"]), []);
  const [zone, setZone] = useState(user?.timezone ?? "UTC");
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<unknown>(null);
  async function save() {
    setError(null);
    try {
      await api.updateMe(zone);
      setSaved(true);
    } catch (caught) {
      setError(caught);
    }
  }
  return (
    <Panel as="section" aria-labelledby="tz" className="flex flex-col gap-4">
      <h2 id="tz" className="flex items-center gap-2.5 text-title text-ink">
        <Icon name="clock" className="size-5 text-signal" />
        Your timezone
      </h2>
      <p>Used for daily limits and for showing times. Each plan&apos;s posting times keep their own timezone.</p>
      <select aria-labelledby="tz" value={zone} onChange={(event) => { setZone(event.target.value); setSaved(false); }} className={`${selectClass} max-w-sm`}>
        {zones.map((name) => <option key={name}>{name}</option>)}
      </select>
      <div className="flex items-center gap-4">
        <Button onClick={save} icon="check">Save timezone</Button>
        <SavedNote show={saved}>Saved. Reload to see times in it.</SavedNote>
      </div>
      <ErrorNote error={error} />
    </Panel>
  );
}

function UsageTable() {
  const [limits, setLimits] = useState<LimitUsage[] | null>(null);
  useEffect(() => { api.usage().then((usage) => setLimits(usage.limits)).catch(() => setLimits([])); }, []);
  if (!limits) return <SkeletonList rows={4} label="Loading limits" />;
  const counted = limits.filter((limit) => limit.period !== "setting");
  return (
    <Panel as="section" aria-labelledby="usage">
      <h2 id="usage" className="flex items-center gap-2.5 text-title text-ink">
        <Icon name="layers" className="size-5 text-signal" />
        Free plan limits
      </h2>
      <ul className="stagger mt-4">
        {counted.map((limit, index) => {
          const share = limit.limit ? Math.min(1, limit.used / limit.limit) : 0;
          const tone = share >= 1 ? "bg-danger" : share >= 0.8 ? "bg-caution" : "bg-ink";
          return (
            <li key={limit.resource} className="border-b border-ink/8 py-3.5 last:border-b-0">
              <div className="flex justify-between gap-4">
                <span className="text-ink">{limit.description}</span>
                <span className={`shrink-0 tabular-nums ${share >= 1 ? "text-danger" : ""}`}>
                  {limit.used} of {limit.limit}
                  {limit.period === "day" ? " today" : ""}
                </span>
              </div>
              <div className="mt-2.5 h-1.5 bg-mist" aria-hidden="true">
                <div
                  className={`fill-slow h-full ${tone}`}
                  style={{ width: `${share * 100}%`, "--delay": `${index * 90 + 150}ms` } as React.CSSProperties}
                />
              </div>
            </li>
          );
        })}
      </ul>
    </Panel>
  );
}

function NewRecoveryCodes() {
  const [codes, setCodes] = useState<string[] | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const result = await api.newRecoveryCodes(String(new FormData(event.currentTarget).get("password")));
      setCodes(result.recovery_codes);
    } catch (caught) {
      setError(caught);
    }
    setBusy(false);
  }
  return (
    <Panel as="section" aria-labelledby="codes" className="flex flex-col gap-4">
      <h2 id="codes" className="flex items-center gap-2.5 text-title text-ink">
        <Icon name="shield" className="size-5 text-signal" />
        Recovery codes
      </h2>
      {codes ? (
        <RecoveryCodes codes={codes} doneLabel="Done" onDone={() => setCodes(null)} />
      ) : (
        <form onSubmit={handleSubmit} className="flex max-w-md flex-col gap-4">
          <p>Make a new set if you have used most of yours. Your old codes stop working.</p>
          <Field label="Your password" name="password" id="confirm-password" type="password" autoComplete="current-password" required revealable />
          <ErrorNote error={error} />
          <Button type="submit" busy={busy} className="self-start" icon="refresh">Make new codes</Button>
        </form>
      )}
    </Panel>
  );
}

export default function SettingsPage() {
  return (
    <>
      <PageHeader title="Settings" />
      <div className="mt-10 grid items-start gap-8 xl:grid-cols-2">
        <div className="flex flex-col gap-8">
          <TimezoneSetting />
          <NewRecoveryCodes />
        </div>
        <UsageTable />
      </div>
    </>
  );
}
