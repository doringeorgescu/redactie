import Link from "next/link";
import { notFound } from "next/navigation";
import BiasBar from "@/components/BiasBar";
import ExtLink from "@/components/ExtLink";
import { Alert, Arrow, Check, Eye, Split } from "@/components/Icons";
import OwnerBar from "@/components/OwnerBar";
import SectionNav from "@/components/SectionNav";
import StoryImage from "@/components/StoryImage";
import { getStory, mayExistStory } from "@/lib/data";
import { CATEGORY_LABELS, LEAN_LABELS, SEVERITY_LABELS, formatDate, shortQuote } from "@/lib/format";

export const revalidate = 3600;
export const dynamicParams = true;

// Fără pagini pregătite la build; prima vizită o generează, apoi se reîmprospătează orar.
export function generateStaticParams() {
  return [];
}

const SECTIONS = [
  { id: "comun", label: "Partea comună" },
  { id: "diferente", label: "Unde diferă" },
  { id: "titluri", label: "Cum au titrat" },
  { id: "lipseste", label: "Ce lipsește" },
  { id: "semnalari", label: "Semnalări" },
];

function Section({
  id,
  title,
  icon,
  children,
}: {
  id: string;
  title: string;
  icon: React.ReactNode;
  children: React.ReactNode;
}) {
  return (
    <section id={id} className="card p-6 md:p-8">
      <h2 className="flex items-center gap-2.5 text-xl font-semibold tracking-tight">
        <span className="glass grid h-8 w-8 place-items-center rounded-full">{icon}</span>
        {title}
      </h2>
      <div className="mt-5 space-y-4">{children}</div>
    </section>
  );
}

const SEVERITY_DOT = { low: "bg-stone-400", medium: "bg-amber-500", high: "bg-red-500" } as const;

export async function generateMetadata({ params }: PageProps<"/story/[id]">) {
  const { id } = await params;
  if (!/^\d{1,9}$/.test(id) || !(await mayExistStory(Number(id)))) return {};
  const story = await getStory(Number(id));
  return story ? { title: story.summary.title, description: story.summary.summary.slice(0, 200) } : {};
}

export default async function StoryPage({ params }: PageProps<"/story/[id]">) {
  const { id } = await params;
  // Max 9 cifre: un număr mai mare nu încape în coloana `integer` și ar da eroare 500 în loc de 404.
  if (!/^\d{1,9}$/.test(id)) notFound();
  if (!(await mayExistStory(Number(id)))) notFound();
  const story = await getStory(Number(id));
  if (!story) notFound();

  const names = Object.fromEntries(story.articles.map((a) => [a.slug, a.name]));
  const name = (slug: string) => names[slug] ?? slug;
  const total = story.articles.length;
  const hero = story.articles.find((a) => a.image)?.image ?? null;

  return (
    <>
      <div className="grid items-end gap-8 md:grid-cols-5">
        <div className="md:col-span-3">
          <p className="text-sm font-medium uppercase tracking-widest text-muted">
            {formatDate(story.runDate)}
          </p>
          <h1 className="mt-3 text-3xl font-extrabold leading-[1.08] tracking-tight md:text-5xl">
            {story.summary.title}
          </h1>
          <p className="mt-5 text-lg leading-relaxed text-muted">{story.summary.summary}</p>
        </div>
        <StoryImage src={hero} alt="" className="aspect-[4/3] rounded-3xl md:col-span-2" />
      </div>

      {story.update && (
        <div className="card mt-8 p-6">
          <h2 className="text-sm font-semibold uppercase tracking-widest text-muted">
            Update față de {formatDate(story.update.previous_date)}
          </h2>
          <p className="mt-3 leading-relaxed">{story.update.note}</p>
          <p className="mt-3 text-sm">
            <Link href={`/story/${story.update.previous_story_id}`} className="underline underline-offset-4">
              Vezi povestea de atunci
            </Link>
          </p>
        </div>
      )}

      <div className="card mt-8 p-6">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h2 className="text-sm font-semibold uppercase tracking-widest text-muted">Acoperire</h2>
          <p className="text-sm text-muted">
            <strong className="text-foreground">{story.blindspot.sources}</strong> surse ·{" "}
            <strong className="text-foreground">{story.blindspot.owners}</strong> proprietari diferiți
          </p>
        </div>
        <div className="mt-4">
          <BiasBar leans={story.articles.map((a) => a.lean)} size="lg" legend />
        </div>
        <div className="mt-5 max-w-sm">
          <OwnerBar owners={story.blindspot.owners} total={story.blindspot.total_owners} />
          <p className="mt-1.5 text-xs text-muted">
            Proprietari care au acoperit povestea, din {story.blindspot.total_owners} monitorizați
          </p>
        </div>
      </div>

      <SectionNav items={SECTIONS} />

      <div className="mt-6 space-y-5">
        <Section id="comun" title="Partea comună" icon={<Check />}>
          {story.comparison.shared_facts.length === 0 && <p className="text-muted">Nimic de afișat.</p>}
          <ul className="space-y-3">
            {story.comparison.shared_facts.map((f, i) => (
              <li key={i} className="flex flex-wrap items-start justify-between gap-x-4 gap-y-1.5">
                <span className="max-w-2xl leading-relaxed">{f.fact}</span>
                <span className="pill glass shrink-0 !py-0.5 text-xs text-muted">
                  confirmat de {f.supported_by.length}/{total}
                </span>
              </li>
            ))}
          </ul>
        </Section>

        <Section id="diferente" title="Unde diferă" icon={<Split />}>
          {story.comparison.divergences.length === 0 && (
            <p className="text-muted">Nu am găsit diferențe concrete verificabile prin citat.</p>
          )}
          {story.comparison.divergences.map((d, i) => (
            <div key={i}>
              <h3 className="font-semibold">{d.topic}</h3>
              <div className="mt-3 grid gap-3 md:grid-cols-2">
                {d.versions.map((v, j) => (
                  <div key={j} className="rounded-2xl border border-line bg-foreground/[0.03] p-4">
                    <p className="text-sm font-semibold">{name(v.source)}</p>
                    <p className="mt-1 text-sm leading-relaxed">{v.claim}</p>
                    <blockquote className="mt-3 border-l-2 border-accent pl-3 text-sm italic leading-relaxed text-muted">
                      „{shortQuote(v.quote)}”
                    </blockquote>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </Section>

        <Section id="titluri" title="Cum au titrat" icon={<Eye />}>
          <ul className="grid gap-3 md:grid-cols-2">
            {story.articles.map((a) => (
              <li key={a.slug} className="flex gap-3 rounded-2xl border border-line bg-foreground/[0.03] p-3">
                <StoryImage src={a.image} alt="" className="h-20 w-20 shrink-0 rounded-xl" />
                <div className="flex min-w-0 flex-1 flex-col">
                  <p className="text-xs font-semibold uppercase tracking-wide text-muted">
                    {a.name}
                    {a.lean !== "necunoscut" && ` · ${LEAN_LABELS[a.lean]}`}
                  </p>
                  <p className="mt-1 line-clamp-3 text-sm font-medium leading-snug">{a.title}</p>
                  <ExtLink href={a.url} className="mt-auto inline-flex items-center gap-1 pt-2 text-xs font-medium text-accent hover:underline">
                    Citește la sursă <Arrow />
                  </ExtLink>
                </div>
              </li>
            ))}
          </ul>
        </Section>

        <Section id="lipseste" title="Ce lipsește" icon={<Eye />}>
          {story.comparison.omissions.length === 0 && <p className="text-muted">Nimic de afișat.</p>}
          <ul className="space-y-3">
            {story.comparison.omissions.map((o, i) => (
              <li key={i} className="leading-relaxed">
                <span className="font-semibold">{name(o.source)}:</span>{" "}
                <span className="text-muted">{o.missing}</span>
              </li>
            ))}
          </ul>
        </Section>

        <Section id="semnalari" title="Detectorul de BS" icon={<Alert />}>
          <p className="text-sm text-muted">
            Semnalări automate, nu verdicte. Citatul e verificat în text; explicația e scrisă de un
            model AI și poate fi greșită.
          </p>
          {story.flags.length === 0 && (
            <p className="text-muted">Nicio semnalare care să treacă verificarea citatului.</p>
          )}
          {story.flags.map((f, i) => (
            <div key={i} className="rounded-2xl border border-line bg-foreground/[0.03] p-4">
              <div className="flex flex-wrap items-center gap-2">
                <span className="pill glass !py-0.5 text-xs">
                  <span className={`h-2 w-2 rounded-full ${SEVERITY_DOT[f.severity]}`} />
                  {CATEGORY_LABELS[f.category] ?? f.category}
                </span>
                <span className="text-xs text-muted">
                  {name(f.source)} · gravitate {SEVERITY_LABELS[f.severity]}
                </span>
              </div>
              <blockquote className="mt-3 border-l-2 border-accent pl-3 text-sm italic leading-relaxed text-muted">
                „{shortQuote(f.quote)}”
              </blockquote>
              <p className="mt-3 text-sm leading-relaxed">{f.explanation}</p>
              <ExtLink href={f.url} className="mt-3 inline-flex items-center gap-1 text-xs font-medium text-accent hover:underline">
                Articolul original <Arrow />
              </ExtLink>
            </div>
          ))}
        </Section>

        <section className="card p-6">
          <h2 className="text-sm font-semibold uppercase tracking-widest text-muted">Sursele</h2>
          <ul className="mt-4 flex flex-wrap gap-2">
            {story.articles.map((a) => (
              <li key={a.slug}>
                <ExtLink href={a.url} className="pill glass !rounded-2xl">
                  {a.name} <span className="text-muted">· {a.owner}</span>{" "}
                  <span className="shrink-0"><Arrow /></span>
                </ExtLink>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </>
  );
}
