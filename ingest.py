"""
ingest.py — Load IMDB TSV files into PostgreSQL
Uses COPY for fast bulk ingestion instead of row-by-row inserts.
Usage: python3 ingest.py
"""

import psycopg2
import time
import os

# ── Database config ────────────────────────────────────────────────────────────
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "imdb",
    "user": "postgres",
    "password": "password",
}

# ── File paths (TSV files should be in same folder as this script) ─────────────
TITLE_BASICS     = "./title.basics.tsv"
NAME_BASICS      = "./name.basics.tsv"
TITLE_PRINCIPALS = "./title.principals.tsv"

# ── Helpers ────────────────────────────────────────────────────────────────────

def connect():
    return psycopg2.connect(**DB_CONFIG)

def create_tables(cur):
    print("Creating tables...")

    cur.execute("DROP TABLE IF EXISTS movies CASCADE;")
    cur.execute("""
        CREATE TABLE movies (
            tconst          TEXT PRIMARY KEY,
            titleType       TEXT,
            primaryTitle    TEXT,
            originalTitle   TEXT,
            isAdult         BOOLEAN,
            startYear       INTEGER,
            endYear         INTEGER,
            runtimeMinutes  INTEGER,
            genres          TEXT
        );
    """)

    cur.execute("DROP TABLE IF EXISTS people CASCADE;")
    cur.execute("""
        CREATE TABLE people (
            nconst              TEXT PRIMARY KEY,
            primaryName         TEXT,
            birthYear           INTEGER,
            deathYear           INTEGER,
            primaryProfession   TEXT,
            knownForTitles      TEXT
        );
    """)

    cur.execute("DROP TABLE IF EXISTS credits CASCADE;")
    cur.execute("""
        CREATE TABLE credits (
            tconst      TEXT,
            ordering    INTEGER,
            nconst      TEXT,
            category    TEXT,
            job         TEXT,
            characters  TEXT
        );
    """)

    print("Tables created.")

def load_file(cur, filepath, table_name):
    """Stream a TSV file directly into a table using PostgreSQL COPY — very fast."""
    if not os.path.exists(filepath):
        print(f"  File not found: {filepath} — skipping.")
        return

    print(f"Loading {table_name} from {filepath}...")
    t0 = time.time()

    with open(filepath, "r", encoding="utf-8") as f:
        f.readline()  # skip header row
        cur.copy_expert(
            f"COPY {table_name} FROM STDIN WITH (FORMAT TEXT, NULL '\\N')",
            f
        )

    print(f"  Done in {time.time() - t0:.1f}s")

def create_indexes(cur):
    print("Creating indexes...")
    t0 = time.time()
    cur.execute("CREATE INDEX IF NOT EXISTS idx_credits_tconst ON credits(tconst);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_credits_nconst ON credits(nconst);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_movies_title   ON movies(primaryTitle);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_movies_year    ON movies(startYear);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_people_name    ON people(primaryName);")
    print(f"  Indexes created in {time.time() - t0:.1f}s")

# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print("Connecting to PostgreSQL...")
    conn = connect()
    cur  = conn.cursor()

    # Skip if data already loaded
    cur.execute("SELECT to_regclass('movies')")
    if cur.fetchone()[0]:
        cur.execute("SELECT 1 FROM movies LIMIT 1")
        if cur.fetchone():
            print("Data already loaded — skipping ingestion.")
            cur.close()
            conn.close()
            return

    create_tables(cur)
    load_file(cur, NAME_BASICS,      "people")
    load_file(cur, TITLE_BASICS,     "movies")
    load_file(cur, TITLE_PRINCIPALS, "credits")
    create_indexes(cur)

    conn.commit()
    cur.close()
    conn.close()
    print("\nIngestion complete!")

if __name__ == "__main__":
    main()