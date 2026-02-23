"""
queries.py — Run 9 queries against the IMDB PostgreSQL database
Usage: python3 queries.py
"""

import psycopg2
from tabulate import tabulate

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "imdb",
    "user": "postgres",
    "password": "password",
}

def connect():
    return psycopg2.connect(**DB_CONFIG)

def header(n, title):
    print(f"\n{'='*60}")
    print(f"  Query {n}: {title}")
    print('='*60)

# ── Queries ───────────────────────────────────────────────────────────────────

def q1_total_movies(cur):
    header(1, "Total number of movies in the database")
    cur.execute("SELECT COUNT(*) FROM movies WHERE titleType = 'movie';")
    print(f"  Total movies: {cur.fetchone()[0]:,}")


def q2_movies_by_year(cur, year=1994):
    header(2, f"Movies released in {year}")
    cur.execute("""
        SELECT primaryTitle, runtimeMinutes, genres
        FROM movies
        WHERE startYear = %s AND titleType = 'movie'
        ORDER BY primaryTitle
        LIMIT 20;
    """, (year,))
    rows = cur.fetchall()
    print(tabulate(rows, headers=["Title", "Runtime (min)", "Genres"], tablefmt="pretty"))
    print(f"  (Showing up to 20)")


def q3_prolific_actors(cur):
    header(3, "Top 10 most prolific actors/actresses")
    cur.execute("""
        SELECT p.primaryName, COUNT(*) AS credits
        FROM credits c
        JOIN people p ON c.nconst = p.nconst
        WHERE c.category IN ('actor', 'actress')
        GROUP BY p.primaryName
        ORDER BY credits DESC
        LIMIT 10;
    """)
    print(tabulate(cur.fetchall(), headers=["Name", "Credits"], tablefmt="pretty"))


def q4_movies_by_person(cur, name="Tom Hanks"):
    header(4, f"All movies featuring: {name}")
    cur.execute("""
        SELECT m.primaryTitle, m.startYear, c.category
        FROM credits c
        JOIN movies m  ON c.tconst = m.tconst
        JOIN people p  ON c.nconst = p.nconst
        WHERE p.primaryName = %s AND m.titleType = 'movie'
        ORDER BY m.startYear;
    """, (name,))
    print(tabulate(cur.fetchall(), headers=["Title", "Year", "Role"], tablefmt="pretty"))


def q5_movies_by_director(cur, name="Steven Spielberg"):
    header(5, f"Movies directed by: {name}")
    cur.execute("""
        SELECT m.primaryTitle, m.startYear, m.genres
        FROM credits c
        JOIN movies m  ON c.tconst = m.tconst
        JOIN people p  ON c.nconst = p.nconst
        WHERE c.category = 'director' AND p.primaryName = %s AND m.titleType = 'movie'
        ORDER BY m.startYear;
    """, (name,))
    print(tabulate(cur.fetchall(), headers=["Title", "Year", "Genres"], tablefmt="pretty"))


def q6_most_common_genre(cur):
    header(6, "Top 10 most common genres")
    cur.execute("""
        SELECT genre, COUNT(*) AS count
        FROM (
            SELECT unnest(string_to_array(genres, ',')) AS genre
            FROM movies
            WHERE genres IS NOT NULL AND titleType = 'movie'
        ) g
        GROUP BY genre
        ORDER BY count DESC
        LIMIT 10;
    """)
    print(tabulate(cur.fetchall(), headers=["Genre", "Count"], tablefmt="pretty"))


def q7_shared_movies(cur, actor1="Brad Pitt", actor2="Matt Damon"):
    header(7, f"Movies featuring BOTH {actor1} AND {actor2}")
    cur.execute("""
        SELECT m.primaryTitle, m.startYear
        FROM movies m
        WHERE m.titleType = 'movie'
        AND m.tconst IN (
            SELECT c.tconst FROM credits c
            JOIN people p ON c.nconst = p.nconst
            WHERE p.primaryName = %s AND c.category IN ('actor','actress')
        )
        AND m.tconst IN (
            SELECT c.tconst FROM credits c
            JOIN people p ON c.nconst = p.nconst
            WHERE p.primaryName = %s AND c.category IN ('actor','actress')
        )
        ORDER BY m.startYear;
    """, (actor1, actor2))
    rows = cur.fetchall()
    if rows:
        print(tabulate(rows, headers=["Title", "Year"], tablefmt="pretty"))
    else:
        print(f"  No shared movies found.")


def q8_longest_movies(cur):
    header(8, "Top 10 longest movies")
    cur.execute("""
        SELECT primaryTitle, startYear, runtimeMinutes, genres
        FROM movies
        WHERE runtimeMinutes IS NOT NULL AND titleType = 'movie'
        ORDER BY runtimeMinutes DESC
        LIMIT 10;
    """)
    print(tabulate(cur.fetchall(), headers=["Title", "Year", "Runtime (min)", "Genres"], tablefmt="pretty"))


def q9_directors_most_genres(cur):
    header(9, "[Custom] Directors who worked across the most distinct genres")
    cur.execute("""
        SELECT p.primaryName,
               COUNT(DISTINCT genre) AS distinct_genres,
               COUNT(DISTINCT m.tconst) AS movies_directed
        FROM credits c
        JOIN people p  ON c.nconst = p.nconst
        JOIN movies m  ON c.tconst = m.tconst,
             LATERAL unnest(string_to_array(m.genres, ',')) AS genre
        WHERE c.category = 'director'
          AND m.titleType = 'movie'
          AND m.genres IS NOT NULL
        GROUP BY p.primaryName
        ORDER BY distinct_genres DESC, movies_directed DESC
        LIMIT 10;
    """)
    print(tabulate(cur.fetchall(), headers=["Director", "Distinct Genres", "Movies Directed"], tablefmt="pretty"))


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Connecting to PostgreSQL...")
    conn = connect()
    cur  = conn.cursor()

    q1_total_movies(cur)
    q2_movies_by_year(cur, year=1994)
    q3_prolific_actors(cur)
    q4_movies_by_person(cur, name="Tom Hanks")
    q5_movies_by_director(cur, name="Steven Spielberg")
    q6_most_common_genre(cur)
    q7_shared_movies(cur, actor1="Brad Pitt", actor2="Matt Damon")
    q8_longest_movies(cur)
    q9_directors_most_genres(cur)

    cur.close()
    conn.close()
    print("\nAll queries complete!")

if __name__ == "__main__":
    main()