import Link from "next/link";
import type { StoryCard as Card } from "@/lib/data";
import OwnerBar from "./OwnerBar";
import { Alert } from "./Icons";
import StoryImage from "./StoryImage";

export default function StoryCard({ story, featured = false }: { story: Card; featured?: boolean }) {
  return (
    <article
      className={`card group overflow-hidden transition-transform duration-200 hover:-translate-y-0.5 ${
        featured ? "md:grid md:grid-cols-5" : "flex flex-col"
      }`}
    >
      <Link
        href={`/story/${story.id}`}
        className={`relative block ${featured ? "md:col-span-3" : ""}`}
        tabIndex={-1}
        aria-hidden
      >
        <StoryImage
          src={story.image}
          alt=""
          className={`${featured ? "aspect-[16/10] md:aspect-auto md:h-full md:min-h-80" : "aspect-[16/10]"}`}
        />
        <div className="absolute left-3 top-3 flex gap-2">
          {story.blindspot.blindspot && (
            <span className="pill glass text-foreground">Blindspot</span>
          )}
          {story.hasUpdate && <span className="pill glass text-foreground">Update</span>}
        </div>
        <span className="pill glass absolute bottom-3 left-3 text-foreground">
          {story.blindspot.sources} surse
        </span>
      </Link>

      <div className={`flex flex-1 flex-col p-5 ${featured ? "md:col-span-2 md:p-8" : ""}`}>
        <h2
          className={`font-semibold leading-tight tracking-tight ${
            featured ? "text-2xl md:text-3xl" : "text-xl"
          }`}
        >
          <Link href={`/story/${story.id}`} className="hover:underline decoration-2 underline-offset-4">
            {story.summary.title}
          </Link>
        </h2>
        <p className={`mt-3 text-muted ${featured ? "line-clamp-6" : "line-clamp-3"} text-[0.95rem] leading-relaxed`}>
          {story.summary.summary}
        </p>
        <div className="mt-auto pt-5">
          <OwnerBar owners={story.blindspot.owners} total={story.blindspot.total_owners} />
          <div className="mt-3 flex flex-wrap items-center justify-between gap-2 text-xs text-muted">
            <span>
              {story.blindspot.owners} proprietari diferiți
            </span>
            {story.flags > 0 && (
              <span className="inline-flex items-center gap-1 text-amber-700 dark:text-amber-400">
                <Alert />
                {story.flags} {story.flags === 1 ? "semnalare" : "semnalări"}
              </span>
            )}
          </div>
        </div>
      </div>
    </article>
  );
}
