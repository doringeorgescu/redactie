import StoryList from "@/components/StoryList";
import { getLatestDigest, getStoryCards } from "@/lib/data";

export const metadata = { title: "Blindspots" };
export const revalidate = 3600;

export default async function Blindspots() {
  const digest = await getLatestDigest();
  const stories = digest
    ? (await getStoryCards(digest.run_date)).filter((s) => s.blindspot.blindspot)
    : [];
  return (
    <>
      <h1 className="text-4xl font-extrabold tracking-tight md:text-5xl">Blindspots</h1>
      <p className="mt-4 max-w-2xl text-lg leading-relaxed text-muted">
        Povești acoperite de cel mult 3 proprietari de presă diferiți din cei monitorizați. Pentru
        aproape toate sursele nu avem o orientare verificabilă, deci numărăm proprietarii.
      </p>
      <div className="mt-8">
        {stories.length ? (
          <StoryList stories={stories} hero={false} />
        ) : (
          <div className="card p-8 text-muted">
            Azi nicio poveste analizată nu are acoperire atât de mică: cele mai importante povești
            sunt, de regulă, acoperite de mulți proprietari.
          </div>
        )}
      </div>
    </>
  );
}
