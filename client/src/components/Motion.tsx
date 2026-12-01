"use client";

/*
 * Small motion helpers shared by several screens. Each one checks
 * "reduce motion" itself and shows the end state at once when it is on.
 */

import { useEffect, useRef, useState } from "react";

export function prefersReducedMotion(): boolean {
  return typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

/**
 * Reveals its content when it scrolls into view (landing page only). A
 * section that is already on screen when the page opens is not hidden, it
 * just plays its entrance; with reduced motion it is shown as it is.
 */
export function Reveal({
  children,
  className = "",
  delay = 0,
  as: Tag = "div",
  ...rest
}: {
  children: React.ReactNode;
  className?: string;
  delay?: number;
  as?: "div" | "section" | "li" | "ol";
} & React.HTMLAttributes<HTMLElement>) {
  const ref = useRef<HTMLElement>(null);

  useEffect(() => {
    const element = ref.current;
    if (!element) return;
    if (prefersReducedMotion() || element.getBoundingClientRect().top < window.innerHeight * 0.9) {
      element.dataset.reveal = "shown";
      return;
    }
    element.dataset.reveal = "hidden";
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return;
        element.dataset.reveal = "shown";
        observer.disconnect();
      },
      { rootMargin: "0px 0px -12% 0px" },
    );
    observer.observe(element);
    return () => observer.disconnect();
  }, []);

  return (
    <Tag
      {...rest}
      ref={ref as React.Ref<never>}
      className={className}
      style={{ ...rest.style, "--reveal-delay": `${delay}ms` } as React.CSSProperties}
    >
      {children}
    </Tag>
  );
}

function easeOutExpo(t: number): number {
  return t === 1 ? 1 : 1 - 2 ** (-10 * t);
}

/**
 * A number that counts up to its value when it first appears or changes.
 * Screen readers get the final value only.
 */
export function CountUp({ value, duration = 900 }: { value: number; duration?: number }) {
  const [shown, setShown] = useState(0);
  const from = useRef(0);

  useEffect(() => {
    if (prefersReducedMotion()) {
      from.current = value;
      setShown(value);
      return;
    }
    const start = performance.now();
    const origin = from.current;
    let frame = requestAnimationFrame(function step(now) {
      const progress = Math.min(1, (now - start) / duration);
      setShown(Math.round(origin + (value - origin) * easeOutExpo(progress)));
      if (progress < 1) frame = requestAnimationFrame(step);
      else from.current = value;
    });
    return () => cancelAnimationFrame(frame);
  }, [value, duration]);

  return (
    <>
      <span aria-hidden="true" className="tabular-nums">
        {shown}
      </span>
      <span className="sr-only">{value}</span>
    </>
  );
}

/** The brand mark: a staircase of pixels, the steps a post climbs. */
export function Logo({ className = "size-5", onDark = false }: { className?: string; onDark?: boolean }) {
  const on = onDark ? "bg-paper" : "bg-ink";
  const accent = "bg-signal";
  const cells = [0, 0, 2, 0, 1, 1, 1, 1, 1];
  return (
    <span aria-hidden="true" className={`grid shrink-0 grid-cols-3 gap-[1.5px] ${className}`}>
      {cells.map((cell, index) => (
        <span key={index} className={cell === 0 ? "" : cell === 2 ? accent : on} />
      ))}
    </span>
  );
}
