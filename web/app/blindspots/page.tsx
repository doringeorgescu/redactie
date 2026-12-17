import StoryList from "@/components/StoryList";
import { getLatestDigest, getStoryCards } from "@/lib/data";

export const revalidate = 3600;

export default async function Blindspots() {
  const digest = await getLatestDigest();
  const stories = digest
    ? (await getStoryCards(digest.run_date)).filter((s) => s.blindspot.blindspot)
    : [];
  return (
    <>
      <h1 className="text-3xl font-bold">Blindspots</h1>
      <p className="mt-3 text-stone-700 dark:text-stone-300">
        Povești acoperite de cel mult 3 proprietari de presă diferiți din cei monitorizați.
        Etichetele stânga/dreapta lipsesc pentru aproape toate sursele, deci numărăm proprietarii.
      </p>
      <div className="mt-6">
        {stories.length ? (
          <StoryList stories={stories} />
        ) : (
          <p className="text-stone-500">
            Azi nicio poveste analizată nu are acoperire atât de mică: cele mai importante
            povești sunt, de regulă, acoperite de mulți proprietari.
          </p>
        )}
      </div>
    </>
  );
}
