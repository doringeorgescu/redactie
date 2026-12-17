-- Scriptul poate fi rulat de oricâte ori: IF NOT EXISTS peste tot.
CREATE TABLE IF NOT EXISTS sources (
    id        serial PRIMARY KEY,
    slug      text NOT NULL UNIQUE,
    name      text NOT NULL,
    homepage  text,
    rss_url   text NOT NULL,
    lean      text NOT NULL DEFAULT 'necunoscut'
              CHECK (lean IN ('stanga','centru-stanga','centru','centru-dreapta','dreapta','necunoscut')),
    owner     text,
    notes     text,
    active    boolean NOT NULL DEFAULT true
);

CREATE TABLE IF NOT EXISTS articles (
    id           serial PRIMARY KEY,
    source_id    integer NOT NULL REFERENCES sources(id),
    url          text NOT NULL UNIQUE,   -- cheia idempotenței: același articol nu intră de două ori
    title        text NOT NULL,
    summary      text,
    full_text    text,
    embedding    real[],
    published_at timestamptz,
    fetched_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS articles_published_idx ON articles (published_at);

CREATE TABLE IF NOT EXISTS stories (
    id         serial PRIMARY KEY,
    run_date   date NOT NULL,
    title      text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS story_articles (
    story_id   integer NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
    article_id integer NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
    PRIMARY KEY (story_id, article_id)
);

CREATE TABLE IF NOT EXISTS analyses (
    id         serial PRIMARY KEY,
    story_id   integer NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
    kind       text NOT NULL CHECK (kind IN ('comparison','bs_report','summary','blindspot')),
    data       jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS digests (
    id         serial PRIMARY KEY,
    run_date   date NOT NULL UNIQUE,
    data       jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS runs (
    id                serial PRIMARY KEY,
    started_at        timestamptz NOT NULL DEFAULT now(),
    finished_at       timestamptz,
    status            text NOT NULL,
    stories_processed integer NOT NULL DEFAULT 0,
    input_tokens      bigint NOT NULL DEFAULT 0,
    output_tokens     bigint NOT NULL DEFAULT 0,
    est_cost_usd      numeric(10,6) NOT NULL DEFAULT 0,
    error             text
);

-- Sursele cu același proprietar se numără o singură dată.
ALTER TABLE sources ADD COLUMN IF NOT EXISTS owner_group text;

-- Adresa imaginii articolului (doar legătură, imaginea nu se copiază).
ALTER TABLE articles ADD COLUMN IF NOT EXISTS image_url text;

-- Faza 14: povești care continuă de la o zi la alta.
ALTER TABLE stories ADD COLUMN IF NOT EXISTS previous_story_id integer REFERENCES stories(id) ON DELETE SET NULL;
ALTER TABLE analyses DROP CONSTRAINT IF EXISTS analyses_kind_check;
ALTER TABLE analyses ADD CONSTRAINT analyses_kind_check
    CHECK (kind IN ('comparison','bs_report','summary','blindspot','update'));
