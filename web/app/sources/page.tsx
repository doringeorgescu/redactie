import ExtLink from "@/components/ExtLink";
import { Arrow } from "@/components/Icons";
import { getSources } from "@/lib/data";
import { LEAN_LABELS } from "@/lib/format";

export const metadata = { title: "Surse" };
export const revalidate = 3600;

export default async function Sources() {
  const sources = await getSources();
  return (
    <>
      <h1 className="text-4xl font-extrabold tracking-tight md:text-5xl">Surse</h1>
      <p className="mt-4 max-w-2xl text-lg leading-relaxed text-muted">
        Orientarea și proprietarul sunt propuse pe baza unor informații publice, cu motivarea de mai
        jos, și sunt aprobate de autorul proiectului. Nu sunt fapte certe, iar datele despre
        proprietari pot fi depășite. Unde nu există o bază verificabilă, scrie „neîncadrată”.
      </p>
      <ul className="mt-8 grid gap-4 md:grid-cols-2">
        {sources.map((s) => (
          <li key={s.slug} className="card flex flex-col p-5">
            <div className="flex items-start justify-between gap-3">
              <h2 className="text-lg font-semibold tracking-tight">{s.name}</h2>
              <ExtLink href={s.homepage} className="pill glass shrink-0">
                Site <Arrow />
              </ExtLink>
            </div>
            <p className="mt-2 text-sm">
              <span className="pill glass mr-2 !py-0.5 text-xs">{LEAN_LABELS[s.lean] ?? s.lean}</span>
              {s.owner}
            </p>
            <p className="mt-3 break-words text-xs leading-relaxed text-muted">{s.notes}</p>
          </li>
        ))}
      </ul>
    </>
  );
}
