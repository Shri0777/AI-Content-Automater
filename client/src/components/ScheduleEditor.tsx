"use client";

/*
 * Edit a plan's posting times: some weekdays, at some local times, in one
 * timezone. A plan can have several rules (for example weekdays at 09:00,
 * weekends at 11:00).
 */

import { useMemo } from "react";

import { Icon } from "@/components/Icon";
import { selectClass } from "@/components/ui";
import { WEEKDAYS } from "@/lib/format";
import type { ScheduleRule } from "@/lib/types";

function allTimezones(): string[] {
  return typeof Intl.supportedValuesOf === "function" ? Intl.supportedValuesOf("timeZone") : ["UTC"];
}

const timeClass =
  "min-h-11 border border-ink/25 bg-paper px-2 text-ink tabular-nums transition-[border-color,box-shadow] duration-200 hover:border-ink/60 focus:border-signal focus:shadow-[0_0_0_3px_rgb(0_71_255/0.12)]";

function RuleEditor({ rule, onChange, onRemove, index }: { rule: ScheduleRule; onChange: (rule: ScheduleRule) => void; onRemove: () => void; index: number }) {
  const zones = useMemo(() => allTimezones(), []);

  function toggleDay(day: number) {
    const days = rule.days_of_week.includes(day)
      ? rule.days_of_week.filter((d) => d !== day)
      : [...rule.days_of_week, day].sort();
    onChange({ ...rule, days_of_week: days });
  }

  function setTime(position: number, value: string) {
    const times = [...rule.times];
    times[position] = value;
    onChange({ ...rule, times });
  }

  return (
    <fieldset className="drop-in border border-ink/15 bg-paper p-4 sm:p-5">
      <legend className="flex items-center gap-2 px-1.5 text-ink">
        <Icon name="clock" className="size-4 text-signal" />
        Posting times {index + 1}
      </legend>
      <div role="group" aria-label="Days" className="grid grid-cols-7 gap-1 sm:flex sm:flex-wrap">
        {WEEKDAYS.map((name, day) => {
          const on = rule.days_of_week.includes(day);
          return (
            <button
              key={name}
              type="button"
              aria-pressed={on}
              onClick={() => toggleDay(day)}
              className={`min-h-11 min-w-0 border px-1 text-sm transition-[background-color,border-color,color,transform] duration-200 active:scale-95 sm:min-w-12 sm:px-2 sm:text-base ${
                on ? "border-ink bg-ink text-paper" : "border-ink/20 text-ink hover:border-ink hover:bg-wash"
              }`}
            >
              {name}
            </button>
          );
        })}
      </div>
      <div className="mt-5 flex flex-wrap items-end gap-3">
        {rule.times.map((time, position) => (
          <label key={position} className="flex flex-col gap-1 text-sm">
            Time {position + 1}
            <input type="time" value={time} required onChange={(event) => setTime(position, event.target.value)} className={timeClass} />
          </label>
        ))}
        <button
          type="button"
          className="inline-flex min-h-11 items-center gap-1.5 px-2 text-signal underline-offset-4 hover:underline"
          onClick={() => onChange({ ...rule, times: [...rule.times, "18:00"] })}
        >
          <Icon name="plus" className="size-4" />
          Add a time
        </button>
        {rule.times.length > 1 && (
          <button type="button" className="min-h-11 px-2 underline-offset-4 hover:underline" onClick={() => onChange({ ...rule, times: rule.times.slice(0, -1) })}>
            Remove last time
          </button>
        )}
      </div>
      <label className="mt-5 flex flex-col gap-1 text-sm">
        Timezone
        <select value={rule.timezone} onChange={(event) => onChange({ ...rule, timezone: event.target.value })} className={`${selectClass} max-w-sm`}>
          {zones.map((zone) => (
            <option key={zone}>{zone}</option>
          ))}
        </select>
      </label>
      <button type="button" onClick={onRemove} className="mt-4 inline-flex min-h-11 items-center gap-1.5 text-danger underline-offset-4 hover:underline">
        <Icon name="trash" className="size-4" />
        Remove these times
      </button>
    </fieldset>
  );
}

export function ScheduleEditor({ rules, onChange, defaultTimezone }: { rules: ScheduleRule[]; onChange: (rules: ScheduleRule[]) => void; defaultTimezone: string }) {
  function update(index: number, rule: ScheduleRule) {
    onChange(rules.map((current, position) => (position === index ? rule : current)));
  }
  return (
    <div className="flex flex-col gap-4">
      {rules.map((rule, index) => (
        <RuleEditor key={index} index={index} rule={rule} onChange={(changed) => update(index, changed)} onRemove={() => onChange(rules.filter((_, position) => position !== index))} />
      ))}
      <button
        type="button"
        className="group inline-flex min-h-11 items-center gap-2 self-start border border-dashed border-ink/35 px-4 text-ink transition-colors hover:border-ink hover:bg-wash"
        onClick={() => onChange([...rules, { days_of_week: [0, 1, 2, 3, 4], times: ["09:00"], timezone: defaultTimezone }])}
      >
        <Icon name="plus" className="size-4 transition-transform duration-300 group-hover:rotate-90" />
        Add posting times
      </button>
      {rules.length === 0 && <p className="text-sm">No posting times: posts are only made when you choose “Make a post now”.</p>}
    </div>
  );
}

/** Rules as the API wants them: no empty times or days. */
export function cleanRules(rules: ScheduleRule[]): ScheduleRule[] {
  return rules
    .map((rule) => ({ days_of_week: rule.days_of_week, times: rule.times.filter(Boolean), timezone: rule.timezone }))
    .filter((rule) => rule.days_of_week.length > 0 && rule.times.length > 0);
}
