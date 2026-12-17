import Link from "next/link";
import { getArchive } from "@/lib/data";
import { formatDate } from "@/lib/format";

export const revalidate = 3600;

export const metadata = { title: "Arhivă — Pe Bune" };

export default async function Archive() {
  const days = await getArchive(14);
  return (
    <>
      <header className="max-w-3xl">
        <p className="text-sm font-medium uppercase tracking-widest text-muted">Ultimele 2 săptămâni</p>
        <h1 className="mt-3 text-4xl font-extrabold leading-[1.05] tracking-tight md:text-5xl">Arhivă</h1>
        <p className="mt-4 text-lg text-muted">
          Poveștile zilelor trecute, cu aceleași analize ca în ediția de azi.
        </p>
      </header>
      <div className="mt-10 space-y-5">
        {days.length === 0 && <p className="text-muted">Încă nu există nicio zi arhivată.</p>}
        {days.map((day) => (
          <section key={day.runDate} className="card p-6 md:p-8">
            <p className="text-sm font-medium uppercase tracking-widest text-muted">{formatDate(day.runDate)}</p>
            <h2 className="mt-2 text-xl font-bold leading-tight tracking-tight md:text-2xl">
              <Link href={`/arhiva/${day.runDate}`} className="hover:underline decoration-2 underline-offset-4">
                {day.headline}
              </Link>
            </h2>
            <ul className="mt-4 space-y-2">
              {day.stories.map((story) => (
                <li key={story.id}>
                  <Link href={`/story/${story.id}`} className="text-muted hover:text-foreground hover:underline underline-offset-4">
                    {story.title}
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </>
  );
}
