import type { StoryCard } from "@/lib/data";
import Card from "./StoryCard";

export default function StoryList({ stories, hero = true }: { stories: StoryCard[]; hero?: boolean }) {
  const [first, ...rest] = stories;
  if (!first) return null;
  return (
    <div className="space-y-5">
      {hero ? <Card story={first} featured /> : null}
      <div className="grid gap-5 md:grid-cols-2">
        {(hero ? rest : stories).map((s) => (
          <Card key={s.id} story={s} />
        ))}
      </div>
    </div>
  );
}
