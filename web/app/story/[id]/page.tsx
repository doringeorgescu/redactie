import { notFound } from "next/navigation";
import OwnerBar from "@/components/OwnerBar";
import { getStory } from "@/lib/data";
import { CATEGORY_LABELS, SEVERITY_LABELS, formatDate, safeUrl, shortQuote } from "@/lib/format";

export const revalidate = 3600;
export const dynamicParams = true;

// Fără pagini pregătite la build; prima vizită o generează, apoi se reîmprospătează orar.
export function generateStaticParams() {
  return [];
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="mt-10">
      <h2 className="border-b border-stone-200 pb-2 text-sm font-semibold uppercase tracking-wide text-stone-500 dark:border-stone-800">
        {title}
      </h2>
      <div className="mt-4 space-y-4">{children}</div>
    </section>
  );
}

export default async function StoryPage({ params }: PageProps<"/story/[id]">) {
  const { id } = await params;
  if (!/^\d+$/.test(id)) notFound();
  const story = await getStory(Number(id));
  if (!story) notFound();

  const names = Object.fromEntries(story.articles.map((a) => [a.slug, a.name]));
  const name = (slug: string) => names[slug] ?? slug;
  const total = story.articles.length;

  return (
    <>
      <p className="text-sm uppercase tracking-wide text-stone-500">{formatDate(story.runDate)}</p>
      <h1 className="mt-2 text-3xl font-bold leading-tight">{story.summary.title}</h1>
      <div className="mt-4 max-w-md">
        <OwnerBar owners={story.blindspot.owners} total={story.blindspot.total_owners} />
        <p className="mt-1 text-sm text-stone-500">
          {story.blindspot.sources} surse · {story.blindspot.owners} proprietari diferiți
        </p>
      </div>
      <p className="mt-4 text-stone-700 dark:text-stone-300">{story.summary.summary}</p>

      <Section title="✔ Ce spun toți (miezul comun)">
        {story.comparison.shared_facts.length === 0 && <p className="text-stone-500">Nimic de afișat.</p>}
        {story.comparison.shared_facts.map((f, i) => (
          <p key={i}>
            {f.fact}{" "}
            <span className="whitespace-nowrap rounded bg-stone-200 px-1.5 py-0.5 text-xs dark:bg-stone-800">
              confirmat de {f.supported_by.length}/{total}
            </span>
          </p>
        ))}
      </Section>

      <Section title="⇄ Unde diferă">
        {story.comparison.divergences.length === 0 && (
          <p className="text-stone-500">Nu am găsit diferențe concrete verificabile prin citat.</p>
        )}
        {story.comparison.divergences.map((d, i) => (
          <div key={i}>
            <h3 className="font-medium">{d.topic}</h3>
            <ul className="mt-2 space-y-2">
              {d.versions.map((v, j) => (
                <li key={j} className="text-sm">
                  <strong>{name(v.source)}:</strong> {v.claim}
                  <blockquote className="mt-1 border-l-2 border-stone-300 pl-3 text-stone-600 dark:border-stone-700 dark:text-stone-400">
                    „{shortQuote(v.quote)}”
                  </blockquote>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </Section>

      <Section title="🗞 Cum au titrat">
        <ul className="space-y-2 text-sm">
          {story.articles.map((a) => (
            <li key={a.slug}>
              <strong>{a.name}:</strong> {a.title}
            </li>
          ))}
        </ul>
      </Section>

      <Section title="∅ Ce lipsește">
        {story.comparison.omissions.length === 0 && <p className="text-stone-500">Nimic de afișat.</p>}
        <ul className="space-y-2 text-sm">
          {story.comparison.omissions.map((o, i) => (
            <li key={i}>
              <strong>{name(o.source)}:</strong> {o.missing}
            </li>
          ))}
        </ul>
      </Section>

      <Section title="⚠ Detectorul de BS (semnalări automate, nu verdicte)">
        {story.flags.length === 0 && (
          <p className="text-stone-500">Nicio semnalare care să treacă verificarea citatului.</p>
        )}
        {story.flags.map((f, i) => (
          <div key={i} className="rounded border border-stone-200 p-3 text-sm dark:border-stone-800">
            <p className="font-medium">
              {CATEGORY_LABELS[f.category] ?? f.category}{" "}
              <span className="font-normal text-stone-500">
                · gravitate {SEVERITY_LABELS[f.severity]} · {name(f.source)}
              </span>
            </p>
            <blockquote className="mt-2 border-l-2 border-stone-300 pl-3 text-stone-600 dark:border-stone-700 dark:text-stone-400">
              „{shortQuote(f.quote)}”
            </blockquote>
            <p className="mt-2">{f.explanation}</p>
            <a href={safeUrl(f.url)} rel="noopener noreferrer" className="mt-2 inline-block underline">
              Articolul original →
            </a>
          </div>
        ))}
      </Section>

      <Section title="Sursele">
        <ul className="space-y-1 text-sm">
          {story.articles.map((a) => (
            <li key={a.slug}>
              <a href={safeUrl(a.url)} rel="noopener noreferrer" className="underline">
                {a.name}
              </a>{" "}
              <span className="text-stone-500">· {a.owner}</span>
            </li>
          ))}
        </ul>
      </Section>
    </>
  );
}
