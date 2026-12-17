import Link from "next/link";
import BiasBar from "@/components/BiasBar";
import { Alert, Arrow, Check, Split } from "@/components/Icons";
import StoryImage from "@/components/StoryImage";
import { getLatestDigest, getStats, getStoryCards } from "@/lib/data";
import { formatDate } from "@/lib/format";

export const revalidate = 3600;

const STEPS = [
  {
    icon: <Arrow />,
    title: "Adunăm",
    text: "În fiecare dimineață citim feed-urile a 12 publicații românești și grupăm articolele despre același eveniment.",
  },
  {
    icon: <Split />,
    title: "Comparăm",
    text: "Vezi ce confirmă toate sursele, unde formulările diferă (cu citate) și ce informație lipsește la fiecare.",
  },
  {
    icon: <Alert />,
    title: "Semnalăm",
    text: "Un detector automat marchează probleme concrete: cifre fără sursă, titluri care promit mai mult. Fără verdicte de adevărat sau fals.",
  },
];

// Exemplu ilustrativ pentru a arăta ce înseamnă culorile; nu sunt date reale.
const SAMPLE = ["stanga", "stanga", "centru", "centru", "centru", "dreapta", "dreapta", "necunoscut", "necunoscut"];

export default async function Landing() {
  const [digest, stats] = await Promise.all([getLatestDigest(), getStats()]);
  const cards = digest ? await getStoryCards(digest.run_date) : [];
  const order = digest?.data.story_order ?? [];
  cards.sort((a, b) => order.indexOf(a.id) - order.indexOf(b.id));
  const preview = cards.slice(0, 3);

  return (
    <div className="space-y-24 md:space-y-32">
      <section className="pt-6 text-center md:pt-14">
        <p className="glass pill mx-auto text-muted">Presa românească, citită pe bune</p>
        <h1 className="mx-auto mt-6 max-w-4xl text-5xl font-extrabold leading-[1.02] tracking-tight md:text-8xl">
          Aceeași știre.
          <br />
          <span className="text-muted">Mai multe surse.</span>
        </h1>
        <p className="mx-auto mt-6 max-w-xl text-lg leading-relaxed text-muted md:text-xl">
          Pe Bune pune lângă ele articolele despre același eveniment și îți arată ce spun toate,
          unde diferă și ce lipsește.
        </p>
        <div className="mt-9 flex flex-wrap items-center justify-center gap-3">
          <Link
            href="/azi"
            className="pill !px-6 !py-3 !text-base bg-foreground text-background hover:opacity-90"
          >
            Vezi poveștile de azi <Arrow />
          </Link>
          <Link href="#cum" className="pill glass !px-6 !py-3 !text-base">
            Cum funcționează
          </Link>
        </div>
        <ul className="mx-auto mt-12 flex max-w-2xl flex-wrap justify-center gap-3 text-sm">
          {[
            [`${stats.sources}`, "surse monitorizate"],
            [`${stats.owners}`, "proprietari diferiți"],
            [`${cards.length}`, "povești azi"],
          ].map(([n, label]) => (
            <li key={label} className="glass rounded-full px-4 py-2">
              <strong className="text-base">{n}</strong> <span className="text-muted">{label}</span>
            </li>
          ))}
        </ul>
      </section>

      {preview.length > 0 && digest && (
        <section>
          <div className="flex items-end justify-between gap-4">
            <div>
              <p className="text-sm font-medium uppercase tracking-widest text-muted">
                {formatDate(digest.run_date)}
              </p>
              <h2 className="mt-2 text-3xl font-extrabold tracking-tight md:text-4xl">Pe prima pagină azi</h2>
            </div>
            <Link href="/azi" className="pill glass shrink-0">
              Toate <Arrow />
            </Link>
          </div>
          <ul className="mt-8 grid gap-5 md:grid-cols-3">
            {preview.map((s) => (
              <li key={s.id}>
                <Link href={`/story/${s.id}`} className="card group block h-full overflow-hidden transition-transform hover:-translate-y-0.5">
                  <StoryImage src={s.image} alt="" className="aspect-[16/10]" />
                  <div className="p-5">
                    <h3 className="line-clamp-3 text-lg font-semibold leading-snug tracking-tight group-hover:underline">
                      {s.summary.title}
                    </h3>
                    <div className="mt-4">
                      <BiasBar leans={s.leans} />
                      <p className="mt-2 text-xs text-muted">
                        {s.blindspot.sources} surse · {s.blindspot.owners} proprietari
                      </p>
                    </div>
                  </div>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section id="cum">
        <h2 className="text-3xl font-extrabold tracking-tight md:text-4xl">Cum funcționează</h2>
        <ol className="mt-8 grid gap-5 md:grid-cols-3">
          {STEPS.map((s, i) => (
            <li key={s.title} className="card p-6">
              <div className="flex items-center justify-between">
                <span className="glass grid h-10 w-10 place-items-center rounded-full">{s.icon}</span>
                <span className="text-sm font-semibold text-muted">0{i + 1}</span>
              </div>
              <h3 className="mt-6 text-xl font-semibold tracking-tight">{s.title}</h3>
              <p className="mt-2 leading-relaxed text-muted">{s.text}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="grid items-center gap-10 md:grid-cols-2">
        <div>
          <h2 className="text-3xl font-extrabold tracking-tight md:text-4xl">Vezi cine a acoperit povestea</h2>
          <p className="mt-4 text-lg leading-relaxed text-muted">
            Fiecare poveste are o bară cu orientarea surselor care au scris despre ea și numărul de
            proprietari diferiți. Dacă o poveste apare doar la câțiva, e un blindspot.
          </p>
          <p className="mt-4 text-sm leading-relaxed text-muted">
            Orientarea o arătăm doar unde avem o bază verificabilă. Restul rămân „neîncadrate”
            (hașurat), nu le împărțim artificial între tabere.
          </p>
        </div>
        <div className="card p-6">
          <p className="text-xs font-semibold uppercase tracking-widest text-muted">Exemplu ilustrativ</p>
          <p className="mt-3 text-lg font-semibold leading-snug tracking-tight">
            Cum ar arăta o poveste acoperită de toate taberele
          </p>
          <div className="mt-5">
            <BiasBar leans={SAMPLE} size="lg" legend />
          </div>
        </div>
      </section>

      <section className="card p-8 text-center md:p-14">
        <span className="glass mx-auto grid h-11 w-11 place-items-center rounded-full">
          <Check />
        </span>
        <h2 className="mx-auto mt-5 max-w-2xl text-3xl font-extrabold tracking-tight md:text-4xl">
          Fiecare citat afișat e verificat în textul articolului
        </h2>
        <p className="mx-auto mt-4 max-w-xl leading-relaxed text-muted">
          Analizele sunt generate de modele AI și pot greși; de aceea fiecare afirmație vine cu citat
          exact și link către articolul original, care se deschide într-un tab nou.
        </p>
        <div className="mt-8 flex flex-wrap justify-center gap-3">
          <Link href="/azi" className="pill !px-6 !py-3 !text-base bg-foreground text-background hover:opacity-90">
            Citește poveștile de azi <Arrow />
          </Link>
          <Link href="/about" className="pill glass !px-6 !py-3 !text-base">
            Ce poate și ce nu poate face
          </Link>
        </div>
      </section>
    </div>
  );
}
