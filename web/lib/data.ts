import { unstable_cache } from "next/cache";
import { cache } from "react";
import { sql } from "./db";

export type Summary = { title: string; summary: string };
export type Comparison = {
  shared_facts: { fact: string; supported_by: string[] }[];
  divergences: {
    topic: string;
    versions: { source: string; claim: string; quote: string }[];
  }[];
  omissions: { source: string; missing: string }[];
};
export type BSFlag = {
  category: string;
  severity: "low" | "medium" | "high";
  source: string;
  url: string;
  quote: string;
  explanation: string;
};
export type Blindspot = {
  sources: number;
  owners: number;
  total_owners: number;
  blindspot: boolean;
};
export type StoryUpdate = { note: string; previous_story_id: number; previous_date: string };
export type Digest = {
  headline_of_day: string;
  intro: string;
  story_order: number[];
};
export type StoryCard = {
  id: number;
  summary: Summary;
  flags: number;
  blindspot: Blindspot;
  hasUpdate: boolean;
  image: string | null;
  leans: string[];
  sourceNames: string[];
};
export type StoryArticle = {
  slug: string;
  name: string;
  owner: string;
  lean: string;
  url: string;
  title: string;
  image: string | null;
};
export type StoryDetail = {
  id: number;
  runDate: string;
  summary: Summary;
  comparison: Comparison;
  flags: BSFlag[];
  blindspot: Blindspot;
  update: StoryUpdate | null;
  articles: StoryArticle[];
};

export async function getLatestDigest() {
  const rows = await sql`
    SELECT run_date::text AS run_date, data FROM digests
    ORDER BY run_date DESC LIMIT 1`;
  return rows[0] as { run_date: string; data: Digest } | undefined;
}

// Listele de id-uri/date valide, ținute 5 minute în cache. Un bot care cere mii de ID-uri inexistente
// primește 404 din această listă, fără să mai trezească baza de date (Neon Free are ore de calcul limitate).
const cachedStoryIds = unstable_cache(
  async () => (await sql`SELECT id FROM stories`).map((r) => r.id as number),
  ["valid-story-ids"],
  { revalidate: 300 },
);
const cachedDigestDates = unstable_cache(
  async () => (await sql`SELECT run_date::text AS d FROM digests`).map((r) => r.d as string),
  ["valid-digest-dates"],
  { revalidate: 300 },
);

// false = sigur nu există (fără interogare); true = poate exista, verifică în bază.
// Id-urile sunt seriale: un id sub maximul cunoscut care nu e în listă e un gol, iar unul mult peste
// maxim nu există încă. Doar fereastra imediat peste maxim rămâne „posibilă” (povești apărute după cache).
export async function mayExistStory(id: number) {
  const ids = await cachedStoryIds();
  if (ids.includes(id)) return true;
  const max = Math.max(0, ...ids);
  return id > max && id <= max + 200;
}

export async function mayExistDigest(date: string) {
  const dates = await cachedDigestDates();
  if (dates.includes(date)) return true;
  // O zi nouă (după ultima din cache, până mâine) poate apărea între două reîmprospătări.
  const latest = dates.reduce((a, b) => (a > b ? a : b), "0000-00-00");
  const tomorrow = new Date(Date.now() + 36 * 3600 * 1000).toISOString().slice(0, 10);
  return date > latest && date <= tomorrow;
}

export async function getDigest(runDate: string) {
  const rows = await sql`
    SELECT run_date::text AS run_date, data FROM digests WHERE run_date = ${runDate}`;
  return rows[0] as { run_date: string; data: Digest } | undefined;
}

// Zilele din ultimele `days` zile, cu titlurile poveștilor, pentru pagina de arhivă.
export async function getArchive(days = 14) {
  const digests = await sql`
    SELECT run_date::text AS run_date, data FROM digests
    WHERE run_date >= current_date - ${days}::int ORDER BY run_date DESC`;
  const titles = await sql`
    SELECT st.id, st.run_date::text AS run_date, a.data->>'title' AS title
    FROM stories st JOIN analyses a ON a.story_id = st.id AND a.kind = 'summary'
    WHERE st.run_date >= current_date - ${days}::int`;
  return digests.map((d) => {
    const own = titles.filter((t) => t.run_date === d.run_date);
    const order = (d.data as Digest).story_order;
    own.sort((a, b) => order.indexOf(a.id) - order.indexOf(b.id));
    return {
      runDate: d.run_date as string,
      headline: (d.data as Digest).headline_of_day,
      stories: own.map((t) => ({ id: t.id as number, title: t.title as string })),
    };
  });
}

// Ziua anterioară/următoare care are digest, pentru săgețile de navigare.
export async function getNeighbours(runDate: string) {
  const prev = await sql`
    SELECT run_date::text AS d FROM digests WHERE run_date < ${runDate} ORDER BY run_date DESC LIMIT 1`;
  const next = await sql`
    SELECT run_date::text AS d FROM digests WHERE run_date > ${runDate} ORDER BY run_date LIMIT 1`;
  return { prev: (prev[0]?.d as string) ?? null, next: (next[0]?.d as string) ?? null };
}

export async function getStoryCards(runDate: string): Promise<StoryCard[]> {
  const rows = await sql`
    SELECT st.id, a.kind, a.data FROM stories st
    JOIN analyses a ON a.story_id = st.id
    WHERE st.run_date = ${runDate}`;
  const media = await sql`
    SELECT st.id, s.name, s.lean, ar.image_url FROM stories st
    JOIN story_articles sa ON sa.story_id = st.id
    JOIN articles ar ON ar.id = sa.article_id
    JOIN sources s ON s.id = ar.source_id
    WHERE st.run_date = ${runDate} ORDER BY s.name`;

  const byStory = new Map<number, Record<string, unknown>>();
  for (const row of rows) {
    const entry = byStory.get(row.id) ?? {};
    entry[row.kind] = row.data;
    byStory.set(row.id, entry);
  }
  return [...byStory.entries()]
    .filter(([, e]) => e.summary && e.blindspot)
    .map(([id, e]) => {
      const m = media.filter((r) => r.id === id);
      return {
        id,
        summary: e.summary as Summary,
        flags: ((e.bs_report as { flags: unknown[] } | undefined)?.flags ?? []).length,
        blindspot: e.blindspot as Blindspot,
        hasUpdate: Boolean(e.update),
        image: (m.find((r) => r.image_url)?.image_url as string | undefined) ?? null,
        leans: m.map((r) => r.lean as string),
        sourceNames: m.map((r) => r.name as string),
      };
    });
}

// `cache`: generateMetadata și pagina cer aceeași poveste în aceeași cerere, o singură interogare.
export const getStory = cache(async (id: number): Promise<StoryDetail | null> => {
  const stories = await sql`
    SELECT id, run_date::text AS run_date FROM stories WHERE id = ${id}`;
  if (stories.length === 0) return null;
  const analyses = await sql`SELECT kind, data FROM analyses WHERE story_id = ${id}`;
  const by = Object.fromEntries(analyses.map((r) => [r.kind, r.data]));
  if (!by.summary || !by.comparison || !by.blindspot) return null;
  const articles = await sql`
    SELECT s.slug, s.name, s.owner, s.lean, a.url, a.title, a.image_url
    FROM story_articles sa
    JOIN articles a ON a.id = sa.article_id
    JOIN sources s ON s.id = a.source_id
    WHERE sa.story_id = ${id} ORDER BY s.name`;
  return {
    id,
    runDate: stories[0].run_date,
    summary: by.summary,
    comparison: by.comparison,
    flags: by.bs_report?.flags ?? [],
    blindspot: by.blindspot,
    update: (by.update as StoryUpdate | undefined) ?? null,
    articles: articles.map((r) => ({
      slug: r.slug,
      name: r.name,
      owner: r.owner,
      lean: r.lean,
      url: r.url,
      title: r.title,
      image: r.image_url,
    })),
  };
});

export async function getSources() {
  const rows = await sql`
    SELECT slug, name, homepage, lean, owner, owner_group, notes
    FROM sources WHERE active ORDER BY name`;
  return rows as {
    slug: string;
    name: string;
    homepage: string;
    lean: string;
    owner: string;
    owner_group: string;
    notes: string;
  }[];
}

export async function getStats() {
  const rows = await sql`
    SELECT count(*)::int AS sources, count(DISTINCT owner_group)::int AS owners
    FROM sources WHERE active`;
  return rows[0] as { sources: number; owners: number };
}
