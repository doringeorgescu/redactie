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
      <p className="text-sm uppercase tracking-wide text-stone-500">{formatDate(digest.run_date)}</p>
      <h1 className="mt-2 text-3xl font-bold leading-tight">{digest.data.headline_of_day}</h1>
      <p className="mt-3 text-lg text-stone-700 dark:text-stone-300">{digest.data.intro}</p>
      <div className="mt-6">
        <StoryList stories={cards} />
      </div>
    </>
  );
}
