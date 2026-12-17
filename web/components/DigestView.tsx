import Link from "next/link";
import StoryList from "@/components/StoryList";
import { getNeighbours, getStoryCards, type Digest } from "@/lib/data";
import { formatDate } from "@/lib/format";

export default async function DigestView({
  runDate,
  data,
  nav = false,
}: {
  runDate: string;
  data: Digest;
  nav?: boolean;
}) {
  const cards = await getStoryCards(runDate);
  cards.sort((a, b) => data.story_order.indexOf(a.id) - data.story_order.indexOf(b.id));
  const { prev, next } = nav ? await getNeighbours(runDate) : { prev: null, next: null };

  return (
    <>
      {nav && (
        <div className="mb-6 flex items-center justify-between text-sm">
          {prev ? (
            <Link href={`/arhiva/${prev}`} className="pill glass">← Ziua anterioară</Link>
          ) : (
            <span />
          )}
          <Link href="/arhiva" className="underline underline-offset-4">Toată arhiva</Link>
          {next ? (
            <Link href={`/arhiva/${next}`} className="pill glass">Ziua următoare →</Link>
          ) : (
            <span />
          )}
        </div>
      )}
      <header className="max-w-3xl">
        <p className="text-sm font-medium uppercase tracking-widest text-muted">{formatDate(runDate)}</p>
        <h1 className="mt-3 text-4xl font-extrabold leading-[1.05] tracking-tight md:text-6xl">
          {data.headline_of_day}
        </h1>
        <p className="mt-5 text-lg leading-relaxed text-muted">{data.intro}</p>
      </header>
      <div className="mt-10">
        <StoryList stories={cards} />
      </div>
    </>
  );
}
