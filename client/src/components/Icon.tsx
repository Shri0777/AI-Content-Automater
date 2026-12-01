/*
 * Line icons drawn for this app: 24px grid, 1.5px strokes, square ends, to
 * match the theme's line-art (design/frontend-theme.md). Icons are always
 * decoration next to a text label, so they are hidden from screen readers.
 */

function circle(cx: number, cy: number, r: number): string {
  return `M${cx - r} ${cy}a${r} ${r} 0 1 0 ${r * 2} 0a${r} ${r} 0 1 0 ${-r * 2} 0`;
}

const PATHS = {
  overview: "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z",
  posts: "M8 3h13v13H8zM4 7v14h13",
  plans: "M3 5h18v16H3zM3 10h18M8 3v4M16 3v4M7 14h2M11 14h2M15 14h2M7 17h2M11 17h2",
  accounts: `${circle(6, 12, 2.5)}${circle(18, 6, 2.5)}${circle(18, 18, 2.5)}M8.3 10.9l7.4-3.7M8.3 13.1l7.4 3.7`,
  key: `${circle(8, 15, 4)}M11 12l9-9M16.5 6.5l3 3M14 9l2 2`,
  bell: "M6 16v-5a6 6 0 0 1 12 0v5l2 2H4zM10 20.5a2 2 0 0 0 4 0",
  settings: `M4 7h9M17 7h3M4 17h3M11 17h9${circle(15, 7, 2)}${circle(9, 17, 2)}`,
  signOut: "M10 4H4v16h6M14 8l4 4-4 4M18 12H9",
  plus: "M12 5v14M5 12h14",
  arrowRight: "M5 12h14M13 6l6 6-6 6",
  arrowLeft: "M19 12H5M11 6l-6 6 6 6",
  arrowUpRight: "M7 17L17 7M8 7h9v9",
  check: "M5 12.5l4.5 4.5L19 7",
  close: "M6 6l12 12M18 6L6 18",
  menu: "M4 7h16M4 12h16M4 17h16",
  clock: `${circle(12, 12, 9)}M12 7v5l3 2`,
  news: "M4 5h13v14H6a2 2 0 0 1-2-2zM17 9h3v8a2 2 0 0 1-2 2M8 9h5M8 12.5h5M8 16h3",
  pen: "M4 20l4-1L19 8l-3-3L5 16zM14 7l3 3",
  image: `M3 4h18v16H3z${circle(9, 10, 2)}M3 17l5-5 4 4 3-3 6 6`,
  review: "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM8.5 12l2.5 2.5 4.5-5",
  send: "M4 12l16-8-6 16-3-7zM11 13l9-9",
  person: `${circle(12, 8, 4)}M4 21c1-4 4-6 8-6s7 2 8 6`,
  eye: `M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z${circle(12, 12, 3)}`,
  eyeOff:
    "M3 3l18 18M10.6 5.1A10.9 10.9 0 0 1 12 5c6.5 0 10 7 10 7a17 17 0 0 1-3.2 4.2M6.6 6.6C3.9 8.3 2 12 2 12s3.5 7 10 7c1.8 0 3.4-.5 4.8-1.3M9.9 9.9a3 3 0 0 0 4.2 4.2",
  copy: "M8 8h12v12H8zM4 16V4h12",
  trash: "M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v5M14 11v5",
  pause: "M8 5v14M16 5v14",
  play: "M7 4l13 8-13 8z",
  skip: "M5 5l9 7-9 7zM18 5v14",
  alert: "M12 3l10 18H2zM12 10v4M12 17v.5",
  info: `${circle(12, 12, 9)}M12 11v6M12 7.5v.5`,
  chevronDown: "M6 9l6 6 6-6",
  search: `${circle(11, 11, 7)}M20 20l-4-4`,
  bolt: "M13 2L4 14h7l-1 8 9-12h-7z",
  link: "M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1",
  refresh: "M20 12a8 8 0 1 1-2.3-5.7M20 4v4h-4",
  shield: "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z",
  layers: "M12 3l9 5-9 5-9-5zM3 13l9 5 9-5",
  spark: "M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6",
} as const;

export type IconName = keyof typeof PATHS;

export function Icon({ name, className = "size-5", strokeWidth = 1.5 }: { name: IconName; className?: string; strokeWidth?: number }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={strokeWidth}
      strokeLinecap="square"
      strokeLinejoin="miter"
      aria-hidden="true"
      focusable="false"
      className={`shrink-0 ${className}`}
    >
      <path d={PATHS[name]} />
    </svg>
  );
}

/** A tick that draws itself; for "Saved", "Done", "Copied". */
export function DrawnCheck({ className = "size-5" }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="square" aria-hidden="true" focusable="false" className={`draw shrink-0 ${className}`}>
      <path d="M5 12.5l4.5 4.5L19 7" />
    </svg>
  );
}

/** A small spinner for buttons that are working. */
export function Spinner({ className = "size-4" }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" aria-hidden="true" focusable="false" className={`shrink-0 animate-spin ${className}`}>
      <circle cx="12" cy="12" r="9" stroke="currentColor" strokeOpacity="0.25" strokeWidth="2.5" />
      <path d="M21 12a9 9 0 0 0-9-9" stroke="currentColor" strokeWidth="2.5" />
    </svg>
  );
}
