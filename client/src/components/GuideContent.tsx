import { Icon } from "@/components/Icon";
import type { GuideKind, PostVersion } from "@/lib/types";

/** What each kind of guide is, in the words shown beside the post. */
export const GUIDE_KIND_LABELS: Record<GuideKind, string> = {
  list: "Guide: one item a slide",
  steps: "Guide: step by step",
  compare: "Guide: a side-by-side comparison",
  sheet: "Guide: a reference sheet that stays useful",
};

/** The guide's own content: its sheet, its items or steps, or its table. */
export function GuideContent({ version }: { version: PostVersion }) {
  const kind = version.guide_kind || "sheet";
  if (kind === "compare") return <GuideTable version={version} />;
  if (kind === "list" || kind === "steps") return <GuideItems version={version} steps={kind === "steps"} />;
  if (!version.sheet?.length) return null;
  return (
    <ol aria-label="Reference sheet" className="stagger mb-7 flex flex-col gap-3 border-l-2 border-signal pl-4">
      {version.sheet.map((item, index) => (
        <li key={`${index}-${item.term}`} className="flex gap-3">
          <span className="w-6 shrink-0 text-sm text-signal tabular-nums">{String(index + 1).padStart(2, "0")}</span>
          <span>
            <span className="block font-mono text-[0.95rem] text-ink [overflow-wrap:anywhere]">{item.term}</span>
            <span className="block text-sm">{item.detail}</span>
          </span>
        </li>
      ))}
    </ol>
  );
}

function GuideItems({ version, steps }: { version: PostVersion; steps: boolean }) {
  if (!version.items?.length) return null;
  return (
    <ol aria-label={steps ? "Steps" : "Items"} className="stagger mb-7 flex flex-col gap-5 border-l-2 border-signal pl-4">
      {version.items.map((item, index) => (
        <li key={`${index}-${item.name}`}>
          <p className="text-sm text-signal tabular-nums">{steps ? `Step ${index + 1}` : String(index + 1).padStart(2, "0")}</p>
          <p className="text-lg font-medium text-ink [overflow-wrap:anywhere]">{item.name}</p>
          <p className="text-sm">{item.detail}</p>
          {item.link && (
            <a href={item.link} target="_blank" rel="noreferrer" className="text-sm text-ink underline decoration-ink/30 underline-offset-4 transition-colors hover:decoration-ink [overflow-wrap:anywhere]">
              {item.link.replace(/^https:\/\//, "")}
            </a>
          )}
          {item.chips.length > 0 && (
            <ul aria-label="Proof from the source" className="mt-2 flex flex-wrap gap-2">
              {item.chips.map((chip) => (
                <li key={chip.label + chip.value} className="border border-signal/60 px-2.5 py-0.5 text-sm">
                  {chip.label} <span className="font-medium text-ink">{chip.value}</span>
                </li>
              ))}
            </ul>
          )}
          {item.checks.length > 0 && (
            <ul aria-label="Checklist" className="mt-2 flex flex-col gap-1">
              {item.checks.map((check) => (
                <li key={check} className="flex items-center gap-2 text-sm text-ink">
                  <Icon name="check" className="size-4 shrink-0 text-signal" />
                  {check}
                </li>
              ))}
            </ul>
          )}
        </li>
      ))}
    </ol>
  );
}

function GuideTable({ version }: { version: PostVersion }) {
  const columns = version.table?.columns ?? [];
  const rows = version.table?.rows ?? [];
  if (!columns.length || !rows.length) return null;
  return (
    <div className="mb-7 overflow-x-auto">
      <table className="w-full min-w-[20rem] border-collapse text-left text-sm">
        <caption className="sr-only">Comparison, every cell copied from the article</caption>
        <thead>
          <tr className="border-b-2 border-signal">
            {columns.map((column, index) => (
              <th key={index} scope="col" className="py-2 pr-4 font-medium text-signal">
                {column}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, rowIndex) => (
            <tr key={rowIndex} className="border-b border-ink/10">
              {row.map((cell, index) =>
                index === 0 ? (
                  <th key={index} scope="row" className="py-2 pr-4 font-medium text-ink">
                    {cell}
                  </th>
                ) : (
                  <td key={index} className="py-2 pr-4 text-ink">
                    {cell || "—"}
                  </td>
                ),
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
