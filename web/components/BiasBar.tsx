import { LeanGroup, leanCounts } from "@/lib/format";

const SEGMENTS: { key: LeanGroup; label: string; color: string }[] = [
  { key: "left", label: "Stânga", color: "var(--lean-left)" },
  { key: "center", label: "Centru", color: "var(--lean-center)" },
  { key: "right", label: "Dreapta", color: "var(--lean-right)" },
];

// Distribuția surselor după orientare. Sursele fără o bază verificabilă rămân „neîncadrate” (hașurat),
// nu sunt împărțite artificial între tabere.
export default function BiasBar({
  leans,
  size = "sm",
  legend = false,
}: {
  leans: string[];
  size?: "sm" | "lg";
  legend?: boolean;
}) {
  const counts = leanCounts(leans);
  const total = leans.length || 1;
  const height = size === "lg" ? "h-3.5" : "h-2";
  const parts = [...SEGMENTS, { key: "unknown" as const, label: "Neîncadrate", color: "" }].filter(
    (s) => counts[s.key] > 0,
  );
  const summary = parts.map((p) => `${p.label} ${counts[p.key]}`).join(", ");

  return (
    <div>
      <div className={`flex gap-[3px] ${height}`} role="img" aria-label={`Orientarea surselor: ${summary}`}>
        {parts.map((p) => (
          <div
            key={p.key}
            style={{ flexGrow: counts[p.key] / total, background: p.color || undefined }}
            className={`min-w-1.5 first:rounded-l-full last:rounded-r-full ${p.key === "unknown" ? "hatched" : ""}`}
          />
        ))}
      </div>
      {legend && (
        <ul className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted">
          {[...SEGMENTS, { key: "unknown" as const, label: "Neîncadrate", color: "" }].map((s) => (
            <li key={s.key} className="flex items-center gap-1.5">
              <span
                className={`h-2 w-2 rounded-full ${s.key === "unknown" ? "hatched border border-line" : ""}`}
                style={{ background: s.color || undefined }}
              />
              {s.label} <strong className="font-semibold text-foreground">{counts[s.key]}</strong>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
