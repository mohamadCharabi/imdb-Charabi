from flask import Flask, render_template_string, request
import psycopg2
import psycopg2.extras

app = Flask(__name__)

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "imdb",
    "user": "postgres",
    "password": "password",
}

def get_conn():
    return psycopg2.connect(**DB_CONFIG)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>IMDB Explorer</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, sans-serif; background: #0f0f0f; color: #e0e0e0; }
  header { background: #1a1a2e; padding: 20px 40px; border-bottom: 2px solid #f5c518; }
  header h1 { font-size: 1.8rem; color: #f5c518; }
  .container { max-width: 1100px; margin: 0 auto; padding: 30px 20px; }
  .card { background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 10px; padding: 24px; margin-bottom: 24px; }
  .card h2 { color: #f5c518; margin-bottom: 16px; }
  .search-row { display: flex; gap: 10px; flex-wrap: wrap; align-items: flex-end; }
  label { display: block; color: #aaa; font-size: 0.85rem; margin-bottom: 4px; }
  input, select { background: #0f0f0f; border: 1px solid #3a3a3a; color: #e0e0e0; padding: 9px 12px; border-radius: 6px; font-size: 0.95rem; min-width: 200px; }
  button { background: #f5c518; color: #0f0f0f; border: none; padding: 10px 22px; border-radius: 6px; font-weight: 700; cursor: pointer; }
  table { width: 100%; border-collapse: collapse; margin-top: 18px; font-size: 0.9rem; }
  th { background: #252525; color: #f5c518; padding: 10px 14px; text-align: left; border-bottom: 1px solid #3a3a3a; }
  td { padding: 9px 14px; border-bottom: 1px solid #1f1f1f; }
  tr:hover td { background: #1f1f1f; }
  .count { color: #aaa; font-size: 0.85rem; margin-top: 10px; }
  .no-results { color: #888; text-align: center; padding: 30px; font-style: italic; }
  .tabs { display: flex; gap: 4px; margin-bottom: 20px; flex-wrap: wrap; }
  .tab { padding: 8px 18px; border-radius: 6px 6px 0 0; background: #1a1a1a; border: 1px solid #2a2a2a; border-bottom: none; color: #aaa; text-decoration: none; font-size: 0.9rem; }
  .tab.active { background: #1a1a2e; color: #f5c518; border-color: #f5c518; }
</style>
</head>
<body>
<header><h1>🎬 IMDB Explorer</h1></header>
<div class="container">
  <div class="tabs">
    <a class="tab {{ 'active' if mode == 'search_movies' else '' }}" href="/?mode=search_movies">Search Movies</a>
    <a class="tab {{ 'active' if mode == 'actor' else '' }}" href="/?mode=actor">Actor Filmography</a>
    <a class="tab {{ 'active' if mode == 'director' else '' }}" href="/?mode=director">Director Films</a>
    <a class="tab {{ 'active' if mode == 'shared' else '' }}" href="/?mode=shared">Shared Movies</a>
    <a class="tab {{ 'active' if mode == 'genre' else '' }}" href="/?mode=genre">Browse by Genre</a>
    <a class="tab {{ 'active' if mode == 'top_actors' else '' }}" href="/?mode=top_actors">Top Actors</a>
  </div>

  {% if mode == 'search_movies' %}
  <div class="card">
    <h2>🔍 Search Movies by Title or Year</h2>
    <form method="GET">
      <input type="hidden" name="mode" value="search_movies">
      <div class="search-row">
        <div><label>Title contains</label><input name="title" value="{{ title or '' }}" placeholder="e.g. Dark Knight"></div>
        <div><label>Year</label><input name="year" type="number" value="{{ year or '' }}" placeholder="e.g. 1994" style="min-width:110px"></div>
        <button type="submit">Search</button>
      </div>
    </form>
    {% if rows is not none %}
      {% if rows %}
        <table>
          <tr><th>Title</th><th>Year</th><th>Runtime (min)</th><th>Genres</th></tr>
          {% for r in rows %}<tr><td>{{ r.primarytitle }}</td><td>{{ r.startyear or '—' }}</td><td>{{ r.runtimeminutes or '—' }}</td><td>{{ r.genres or '—' }}</td></tr>{% endfor %}
        </table>
        <div class="count">{{ rows|length }} result(s)</div>
      {% else %}<div class="no-results">No movies found.</div>{% endif %}
    {% endif %}
  </div>

  {% elif mode == 'actor' %}
  <div class="card">
    <h2>🎭 Actor Filmography</h2>
    <form method="GET">
      <input type="hidden" name="mode" value="actor">
      <div class="search-row">
        <div><label>Actor name</label><input name="name" value="{{ name or '' }}" placeholder="e.g. Tom Hanks"></div>
        <button type="submit">Search</button>
      </div>
    </form>
    {% if rows is not none %}
      {% if rows %}
        <table>
          <tr><th>Title</th><th>Year</th><th>Role</th><th>Genres</th></tr>
          {% for r in rows %}<tr><td>{{ r.primarytitle }}</td><td>{{ r.startyear or '—' }}</td><td>{{ r.category }}</td><td>{{ r.genres or '—' }}</td></tr>{% endfor %}
        </table>
        <div class="count">{{ rows|length }} film(s)</div>
      {% else %}<div class="no-results">No results for "{{ name }}".</div>{% endif %}
    {% endif %}
  </div>

  {% elif mode == 'director' %}
  <div class="card">
    <h2>🎬 Director Filmography</h2>
    <form method="GET">
      <input type="hidden" name="mode" value="director">
      <div class="search-row">
        <div><label>Director name</label><input name="name" value="{{ name or '' }}" placeholder="e.g. Christopher Nolan"></div>
        <button type="submit">Search</button>
      </div>
    </form>
    {% if rows is not none %}
      {% if rows %}
        <table>
          <tr><th>Title</th><th>Year</th><th>Runtime (min)</th><th>Genres</th></tr>
          {% for r in rows %}<tr><td>{{ r.primarytitle }}</td><td>{{ r.startyear or '—' }}</td><td>{{ r.runtimeminutes or '—' }}</td><td>{{ r.genres or '—' }}</td></tr>{% endfor %}
        </table>
        <div class="count">{{ rows|length }} film(s)</div>
      {% else %}<div class="no-results">No results for "{{ name }}".</div>{% endif %}
    {% endif %}
  </div>

  {% elif mode == 'shared' %}
  <div class="card">
    <h2>🤝 Movies with Two Actors</h2>
    <form method="GET">
      <input type="hidden" name="mode" value="shared">
      <div class="search-row">
        <div><label>Actor 1</label><input name="actor1" value="{{ actor1 or '' }}" placeholder="e.g. Brad Pitt"></div>
        <div><label>Actor 2</label><input name="actor2" value="{{ actor2 or '' }}" placeholder="e.g. Matt Damon"></div>
        <button type="submit">Search</button>
      </div>
    </form>
    {% if rows is not none %}
      {% if rows %}
        <table>
          <tr><th>Title</th><th>Year</th><th>Genres</th></tr>
          {% for r in rows %}<tr><td>{{ r.primarytitle }}</td><td>{{ r.startyear or '—' }}</td><td>{{ r.genres or '—' }}</td></tr>{% endfor %}
        </table>
        <div class="count">{{ rows|length }} shared film(s)</div>
      {% else %}<div class="no-results">No shared movies found.</div>{% endif %}
    {% endif %}
  </div>

  {% elif mode == 'genre' %}
  <div class="card">
    <h2>🎞️ Browse by Genre</h2>
    <form method="GET">
      <input type="hidden" name="mode" value="genre">
      <div class="search-row">
        <div><label>Genre</label>
          <select name="genre">{% for g in genres %}<option value="{{ g }}" {{ 'selected' if g == genre else '' }}>{{ g }}</option>{% endfor %}</select></div>
        <div><label>Min year</label><input name="year_from" type="number" value="{{ year_from or 1990 }}" style="min-width:100px"></div>
        <div><label>Max year</label><input name="year_to" type="number" value="{{ year_to or 2025 }}" style="min-width:100px"></div>
        <button type="submit">Browse</button>
      </div>
    </form>
    {% if rows is not none %}
      {% if rows %}
        <table>
          <tr><th>Title</th><th>Year</th><th>Runtime (min)</th><th>Genres</th></tr>
          {% for r in rows %}<tr><td>{{ r.primarytitle }}</td><td>{{ r.startyear or '—' }}</td><td>{{ r.runtimeminutes or '—' }}</td><td>{{ r.genres or '—' }}</td></tr>{% endfor %}
        </table>
        <div class="count">{{ rows|length }} film(s)</div>
      {% else %}<div class="no-results">No movies found.</div>{% endif %}
    {% endif %}
  </div>

  {% elif mode == 'top_actors' %}
  <div class="card">
    <h2>⭐ Top 25 Most Prolific Actors</h2>
    {% if rows %}
      <table>
        <tr><th>Rank</th><th>Name</th><th>Credits</th></tr>
        {% for r in rows %}<tr><td>{{ loop.index }}</td><td>{{ r.primaryname }}</td><td>{{ r.credits }}</td></tr>{% endfor %}
      </table>
    {% endif %}
  </div>
  {% endif %}
</div>
</body>
</html>
"""

@app.route("/")
def index():
    mode = request.args.get("mode", "search_movies")
    ctx  = {"mode": mode, "rows": None}
    conn = get_conn()
    cur  = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    try:
        if mode == "search_movies":
            title = request.args.get("title", "").strip()
            year  = request.args.get("year", "").strip()
            ctx["title"] = title
            ctx["year"]  = year
            if title or year:
                sql = "SELECT primaryTitle, startYear, runtimeMinutes, genres FROM movies WHERE titleType = 'movie'"
                params = []
                if title:
                    sql += " AND primaryTitle ILIKE %s"
                    params.append(f"%{title}%")
                if year:
                    sql += " AND startYear = %s"
                    params.append(int(year))
                sql += " ORDER BY startYear, primaryTitle LIMIT 50"
                cur.execute(sql, params)
                ctx["rows"] = cur.fetchall()
        elif mode == "actor":
            name = request.args.get("name", "").strip()
            ctx["name"] = name
            if name:
                cur.execute("""
                    SELECT m.primaryTitle, m.startYear, c.category, m.genres
                    FROM credits c JOIN movies m ON c.tconst = m.tconst JOIN people p ON c.nconst = p.nconst
                    WHERE p.primaryName ILIKE %s AND c.category IN ('actor','actress') AND m.titleType = 'movie'
                    ORDER BY m.startYear
                """, (f"%{name}%",))
                ctx["rows"] = cur.fetchall()
        elif mode == "director":
            name = request.args.get("name", "").strip()
            ctx["name"] = name
            if name:
                cur.execute("""
                    SELECT m.primaryTitle, m.startYear, m.runtimeMinutes, m.genres
                    FROM credits c JOIN movies m ON c.tconst = m.tconst JOIN people p ON c.nconst = p.nconst
                    WHERE c.category = 'director' AND p.primaryName ILIKE %s AND m.titleType = 'movie'
                    ORDER BY m.startYear
                """, (f"%{name}%",))
                ctx["rows"] = cur.fetchall()
        elif mode == "shared":
            actor1 = request.args.get("actor1", "").strip()
            actor2 = request.args.get("actor2", "").strip()
            ctx["actor1"] = actor1
            ctx["actor2"] = actor2
            if actor1 and actor2:
                cur.execute("""
                    SELECT m.primaryTitle, m.startYear, m.genres FROM movies m
                    WHERE m.titleType = 'movie'
                    AND m.tconst IN (SELECT c.tconst FROM credits c JOIN people p ON c.nconst = p.nconst WHERE p.primaryName ILIKE %s AND c.category IN ('actor','actress'))
                    AND m.tconst IN (SELECT c.tconst FROM credits c JOIN people p ON c.nconst = p.nconst WHERE p.primaryName ILIKE %s AND c.category IN ('actor','actress'))
                    ORDER BY m.startYear
                """, (f"%{actor1}%", f"%{actor2}%"))
                ctx["rows"] = cur.fetchall()
        elif mode == "genre":
            cur.execute("SELECT DISTINCT unnest(string_to_array(genres, ',')) AS g FROM movies WHERE genres IS NOT NULL ORDER BY g")
            ctx["genres"] = [r["g"] for r in cur.fetchall()]
            genre     = request.args.get("genre", "Drama")
            year_from = request.args.get("year_from", 1990)
            year_to   = request.args.get("year_to", 2025)
            ctx["genre"] = genre
            ctx["year_from"] = year_from
            ctx["year_to"]   = year_to
            cur.execute("""
                SELECT primaryTitle, startYear, runtimeMinutes, genres FROM movies
                WHERE genres ILIKE %s AND titleType = 'movie' AND startYear BETWEEN %s AND %s
                ORDER BY startYear DESC LIMIT 50
            """, (f"%{genre}%", int(year_from), int(year_to)))
            ctx["rows"] = cur.fetchall()
        elif mode == "top_actors":
            cur.execute("""
                SELECT p.primaryName, COUNT(*) AS credits FROM credits c
                JOIN people p ON c.nconst = p.nconst
                WHERE c.category IN ('actor','actress')
                GROUP BY p.primaryName ORDER BY credits DESC LIMIT 25
            """)
            ctx["rows"] = cur.fetchall()
    finally:
        cur.close()
        conn.close()
    return render_template_string(HTML, **ctx)

if __name__ == "__main__":
    print("Starting IMDB Explorer at http://localhost:5000")
    app.run(debug=True, port=5000)
