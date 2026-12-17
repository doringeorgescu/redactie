import { getSources } from "@/lib/data";
import { safeUrl } from "@/lib/format";

export const revalidate = 3600;

export default async function Sources() {
  const sources = await getSources();
  return (
    <>
      <h1 className="text-3xl font-bold">Surse</h1>
      <p className="mt-3 text-stone-700 dark:text-stone-300">
        Orientarea și proprietarul sunt propuse pe baza unor informații publice, cu motivarea de
        mai jos, și sunt aprobate de autorul proiectului. Nu sunt fapte certe, iar datele despre
        proprietari pot fi depășite. Pentru aproape toate sursele nu există o bază verificabilă
        pentru o orientare stânga/dreapta, deci scrie „necunoscut”.
      </p>
      <ul className="mt-6 divide-y divide-stone-200 dark:divide-stone-800">
        {sources.map((s) => (
          <li key={s.slug} className="py-4">
            <h2 className="font-semibold">
              <a href={safeUrl(s.homepage)} className="hover:underline" rel="noopener noreferrer">
                {s.name}
              </a>
            </h2>
            <p className="text-sm text-stone-600 dark:text-stone-400">
              Orientare: {s.lean} · Proprietar: {s.owner}
            </p>
            <p className="mt-1 text-sm break-words text-stone-500">{s.notes}</p>
          </li>
        ))}
      </ul>
    </>
  );
}
