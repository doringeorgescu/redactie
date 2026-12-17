import Link from "next/link";
import type { StoryCard } from "@/lib/data";
import OwnerBar from "./OwnerBar";

export default function StoryList({ stories }: { stories: StoryCard[] }) {
  return (
    <ol className="divide-y divide-stone-200 dark:divide-stone-800">
      {stories.map((s, i) => (
        <li key={s.id} className="py-6">
          <h2 className="text-xl font-semibold leading-snug">
            <span className="text-stone-400 mr-2">{i + 1}.</span>
            <Link href={`/story/${s.id}`} className="hover:underline">
              {s.summary.title}
            </Link>
          </h2>
          <div className="mt-3 max-w-md">
            <OwnerBar owners={s.blindspot.owners} total={s.blindspot.total_owners} />
            <p className="mt-1 text-sm text-stone-500">
              {s.blindspot.sources} surse · {s.blindspot.owners} proprietari diferiți
            </p>
          </div>
          <p className="mt-3 text-stone-700 dark:text-stone-300">{s.summary.summary}</p>
          <p className="mt-3 flex flex-wrap items-center gap-3 text-sm">
            {s.flags > 0 && (
              <span className="text-amber-700 dark:text-amber-400">
                ⚠ {s.flags} {s.flags === 1 ? "semnalare" : "semnalări"} automate
              </span>
            )}
            {s.blindspot.blindspot && (
              <span className="rounded bg-stone-800 px-2 py-0.5 text-xs font-medium text-white dark:bg-stone-200 dark:text-stone-900">
                BLINDSPOT
              </span>
            )}
            <Link href={`/story/${s.id}`} className="underline">
              Vezi povestea →
            </Link>
          </p>
        </li>
      ))}
    </ol>
  );
}
