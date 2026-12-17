import StoryList from "@/components/StoryList";
import { getLatestDigest, getStoryCards } from "@/lib/data";
import { formatDate } from "@/lib/format";

export const revalidate = 3600;

export default async function Home() {
  const digest = await getLatestDigest();
  if (!digest) return <p>Încă nu există nicio analiză.</p>;

  const cards = await getStoryCards(digest.run_date);
  const order = digest.data.story_order;
  cards.sort((a, b) => order.indexOf(a.id) - order.indexOf(b.id));

  return (
    <>
      <header className="max-w-3xl">
        <p className="text-sm font-medium uppercase tracking-widest text-muted">
          {formatDate(digest.run_date)}
        </p>
        <h1 className="mt-3 text-4xl font-extrabold leading-[1.05] tracking-tight md:text-6xl">
          {digest.data.headline_of_day}
        </h1>
        <p className="mt-5 text-lg leading-relaxed text-muted">{digest.data.intro}</p>
      </header>
      <div className="mt-10">
        <StoryList stories={cards} />
      </div>
    </>
  );
}
