"use client";

/*
 * Small building blocks used on every screen: buttons, form fields, notes,
 * headers, badges and loading placeholders. Square controls and hairlines
 * follow the theme; focus rings come from globals.css, motion from the
 * classes defined there (all of it stops under "reduce motion").
 */

import Link from "next/link";
import { useId, useState } from "react";

import { DrawnCheck, Icon, Spinner, type IconName } from "@/components/Icon";
import { ApiError } from "@/lib/api";
import { isInProgress, STATUS_LABELS } from "@/lib/format";
import type { PostStatus } from "@/lib/types";

const BUTTON_BASE =
  "group relative inline-flex min-h-11 select-none items-center justify-center gap-2 text-base transition-[background-color,border-color,color,box-shadow,transform] duration-200 ease-out active:translate-y-px disabled:cursor-not-allowed disabled:active:translate-y-0";

const BUTTON_STYLES = {
  primary: "px-5 bg-signal text-paper hover:bg-ink hover:shadow-lift disabled:bg-mist disabled:text-body/60 disabled:shadow-none",
  secondary:
    "px-5 border border-ink/25 bg-paper text-ink hover:border-ink hover:bg-wash disabled:opacity-50 disabled:hover:border-ink/25 disabled:hover:bg-paper",
  quiet: "px-1 text-body underline-offset-4 hover:text-ink hover:underline disabled:opacity-50",
  danger: "px-5 border border-danger/40 text-danger hover:border-danger hover:bg-danger hover:text-paper disabled:opacity-50",
};

type Variant = keyof typeof BUTTON_STYLES;

function ButtonInside({ icon, trailing, children }: { icon?: IconName; trailing?: IconName; children: React.ReactNode }) {
  return (
    <>
      {icon && <Icon name={icon} className="size-[1.15rem]" />}
      {children}
      {trailing && <Icon name={trailing} className={`size-[1.15rem] lean ${trailing === "arrowUpRight" ? "lean-up" : ""}`} />}
    </>
  );
}

type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: Variant;
  busy?: boolean;
  icon?: IconName;
  trailing?: IconName;
};

export function Button({ variant = "primary", busy, icon, trailing, className = "", children, ...rest }: ButtonProps) {
  return (
    <button
      {...rest}
      disabled={rest.disabled || busy}
      aria-busy={busy || undefined}
      className={`${BUTTON_BASE} ${BUTTON_STYLES[variant]} ${className}`}
    >
      {busy ? (
        <>
          <Spinner />
          Working…
        </>
      ) : (
        <ButtonInside icon={icon} trailing={trailing}>
          {children}
        </ButtonInside>
      )}
    </button>
  );
}

export function ButtonLink({
  href,
  variant = "primary",
  icon,
  trailing,
  children,
  className = "",
}: {
  href: string;
  variant?: Variant;
  icon?: IconName;
  trailing?: IconName;
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <Link href={href} className={`${BUTTON_BASE} ${BUTTON_STYLES[variant]} ${className}`}>
      <ButtonInside icon={icon} trailing={trailing}>
        {children}
      </ButtonInside>
    </Link>
  );
}

/** "All posts" style links back up a level; the arrow leans on hover. */
export function BackLink({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <Link href={href} className="group inline-flex min-h-11 items-center gap-2 text-body transition-colors hover:text-ink">
      <Icon name="arrowLeft" className="size-4 transition-transform duration-200 group-hover:-translate-x-1" />
      {children}
    </Link>
  );
}

/** A text link with an arrow that leans forward on hover. */
export function ArrowLink({ href, children, className = "" }: { href: string; children: React.ReactNode; className?: string }) {
  return (
    <Link href={href} className={`group inline-flex min-h-11 items-center gap-2 self-start text-body transition-colors hover:text-ink ${className}`}>
      {children}
      <Icon name="arrowRight" className="lean size-4" />
    </Link>
  );
}

/** Shared looks for inputs that are not a <Field>: text areas and selects. */
export const areaClass =
  "border border-body/30 bg-paper p-3 text-ink outline-none transition-[border-color,box-shadow] duration-200 placeholder:text-body/50 hover:border-body/60 focus:border-signal focus:shadow-[0_0_0_3px_rgb(0_71_255/0.12)]";
export const selectClass =
  "min-h-11 w-full min-w-0 border border-ink/25 bg-paper px-2 text-ink transition-[border-color,box-shadow] duration-200 hover:border-ink/60 focus:border-signal focus:shadow-[0_0_0_3px_rgb(0_71_255/0.12)]";

type FieldProps = React.InputHTMLAttributes<HTMLInputElement> & {
  label: string;
  hint?: string;
  errors?: string[];
  /** For passwords: adds a button that shows what was typed. */
  revealable?: boolean;
};

/**
 * A labelled input with an underline that draws in from the left on focus,
 * a hint, and the API's field errors.
 */
export function Field({ label, hint, errors, id, revealable = false, ...rest }: FieldProps) {
  const fieldId = id ?? rest.name;
  const [shown, setShown] = useState(false);
  const describedBy = errors?.length ? `${fieldId}-error` : hint ? `${fieldId}-hint` : undefined;
  const type = revealable && shown ? "text" : rest.type;
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={fieldId} className="text-sm text-body">
        {label}
      </label>
      <div className="relative">
        <input
          id={fieldId}
          aria-invalid={errors?.length ? true : undefined}
          aria-describedby={describedBy}
          {...rest}
          type={type}
          className={`peer w-full border-b border-body/40 bg-transparent py-2 text-lg text-ink outline-none transition-colors duration-200 placeholder:text-body/45 hover:border-body/70 aria-invalid:border-danger ${revealable ? "pr-12" : ""}`}
        />
        <span
          aria-hidden="true"
          className="pointer-events-none absolute inset-x-0 bottom-0 h-0.5 origin-left scale-x-0 bg-signal transition-transform duration-300 ease-out peer-focus:scale-x-100 peer-aria-invalid:bg-danger"
        />
        {revealable && (
          <button
            type="button"
            onClick={() => setShown(!shown)}
            aria-label={shown ? "Hide password" : "Show password"}
            aria-pressed={shown}
            aria-controls={fieldId}
            className="absolute top-1/2 right-0 flex size-11 -translate-y-1/2 items-center justify-center text-body transition-colors hover:text-ink"
          >
            <Icon name={shown ? "eyeOff" : "eye"} />
          </button>
        )}
      </div>
      {hint && !errors?.length && (
        <p id={`${fieldId}-hint`} className="text-sm text-body">
          {hint}
        </p>
      )}
      {errors?.length ? (
        <p id={`${fieldId}-error`} className="nudge-in flex items-start gap-1.5 text-sm text-danger">
          <Icon name="alert" className="mt-px size-4" />
          {errors.join(" ")}
        </p>
      ) : null}
    </div>
  );
}

/** Shows what went wrong and, where the API says, how to fix it. */
export function ErrorNote({ error }: { error: unknown }) {
  if (!error) return null;
  const message = error instanceof ApiError ? error.message : "Something went wrong. Try again.";
  return (
    <p role="alert" className="nudge-in flex items-start gap-2.5 border-l-2 border-danger bg-danger/5 py-2.5 pr-3 pl-3 text-danger">
      <Icon name="alert" className="mt-0.5 size-[1.1rem]" />
      <span>{message}</span>
    </p>
  );
}

export function fieldErrors(error: unknown, name: string): string[] | undefined {
  if (error instanceof ApiError && error.fields[name]) return error.fields[name];
  return undefined;
}

/** "Saved" next to a button: a tick draws itself, and screen readers hear it. */
export function SavedNote({ show, children = "Saved" }: { show: boolean; children?: React.ReactNode }) {
  return (
    <span aria-live="polite" className="inline-flex min-h-6 items-center">
      {show && (
        <span className="nudge-in inline-flex items-center gap-1.5 text-ok">
          <DrawnCheck className="size-[1.1rem]" />
          {children}
        </span>
      )}
    </span>
  );
}

export function PageHeader({
  title,
  intro,
  action,
  eyebrow,
}: {
  title: string;
  intro?: string;
  action?: React.ReactNode;
  /** A short line above the title, such as a greeting. */
  eyebrow?: React.ReactNode;
}) {
  return (
    <header className="relative flex flex-col gap-5 pb-7 sm:flex-row sm:items-end sm:justify-between">
      <div className="max-w-2xl">
        {eyebrow && <p className="mb-3 text-body">{eyebrow}</p>}
        <h1 className="text-headline text-ink">{title}</h1>
        {intro && <p className="mt-3 text-lg">{intro}</p>}
      </div>
      {action && <div className="shrink-0">{action}</div>}
      <span aria-hidden="true" className="absolute inset-x-0 bottom-0 h-px bg-ink/10" />
      <span aria-hidden="true" className="fill-slow absolute bottom-0 left-0 h-px w-24 bg-signal" />
    </header>
  );
}

/** A section's title with its rule; an optional action sits on the right. */
export function SectionHeading({
  id,
  children,
  action,
  icon,
  className = "",
}: {
  id: string;
  children: React.ReactNode;
  action?: React.ReactNode;
  icon?: IconName;
  className?: string;
}) {
  return (
    <div className={`flex items-center justify-between gap-4 border-b border-ink/15 pb-3 ${className}`}>
      <h2 id={id} className="flex items-center gap-2.5 text-title text-ink">
        {icon && <Icon name={icon} className="size-5 text-signal" />}
        {children}
      </h2>
      {action}
    </div>
  );
}

/** A plain bordered box for one group of things. */
export function Panel({ children, className = "", as: Tag = "div", ...rest }: { children: React.ReactNode; className?: string; as?: "div" | "section" } & React.HTMLAttributes<HTMLElement>) {
  return (
    <Tag {...rest} className={`border border-ink/12 bg-paper p-5 sm:p-6 ${className}`}>
      {children}
    </Tag>
  );
}

export function Empty({
  title,
  children,
  icon = "layers",
  action,
}: {
  title: string;
  children?: React.ReactNode;
  icon?: IconName;
  action?: React.ReactNode;
}) {
  return (
    <div className="page-in relative overflow-hidden border border-dashed border-body/35 bg-wash p-8 sm:p-10">
      <div aria-hidden="true" className="dither-still absolute -top-6 -right-6 size-28 rotate-12 opacity-[0.07]" />
      <span className="flex size-12 items-center justify-center bg-paper text-signal shadow-lift">
        <Icon name={icon} className="size-6" />
      </span>
      <p className="mt-5 text-title text-ink">{title}</p>
      {children && <div className="mt-2 max-w-xl">{children}</div>}
      {action && <div className="mt-6">{action}</div>}
    </div>
  );
}

const STATUS_TONE: Partial<Record<PostStatus, string>> = {
  awaiting_approval: "bg-signal text-paper",
  approved: "bg-ink/10 text-ink",
  published: "bg-ok/10 text-ok",
  failed: "bg-danger/10 text-danger",
  rejected: "bg-mist text-body",
  expired: "bg-mist text-body",
  skipped: "bg-mist text-body",
};

/** A post's status. Statuses that mean "working on it" get a live dot. */
export function StatusBadge({ status }: { status: PostStatus }) {
  const working = isInProgress(status);
  const tone = STATUS_TONE[status] ?? (working ? "bg-signal/10 text-signal" : "bg-mist text-ink");
  return (
    <span className={`inline-flex items-center gap-2 px-2.5 py-1 text-sm whitespace-nowrap ${tone}`}>
      <span aria-hidden="true" className="live-dot size-1.5" data-live={working || status === "awaiting_approval"} />
      {STATUS_LABELS[status]}
    </span>
  );
}

/** A small "working" line, for parts of a page that load on their own. */
export function Loading({ label = "Loading" }: { label?: string }) {
  return (
    <p role="status" className="flex items-center gap-2.5 text-body">
      <Spinner />
      {label}…
    </p>
  );
}

/** Grey rows that shimmer where a list is about to appear. */
export function SkeletonList({ rows = 4, label = "Loading" }: { rows?: number; label?: string }) {
  const id = useId();
  return (
    <div role="status" aria-labelledby={id} className="flex flex-col">
      <span id={id} className="sr-only">
        {label}…
      </span>
      {Array.from({ length: rows }, (_, index) => (
        <div key={index} aria-hidden="true" className="flex items-center justify-between gap-6 border-b border-ink/8 py-5">
          <div className="flex flex-1 flex-col gap-2">
            <span className="skeleton h-4 w-2/5 max-w-64" style={{ animationDelay: `${index * 120}ms` }} />
            <span className="skeleton h-3 w-3/5 max-w-96 opacity-70" style={{ animationDelay: `${index * 120 + 60}ms` }} />
          </div>
          <span className="skeleton h-6 w-24" style={{ animationDelay: `${index * 120}ms` }} />
        </div>
      ))}
    </div>
  );
}
