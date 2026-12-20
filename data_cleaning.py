import sqlite3
import pandas as pd

player = "PLAYER_ID"
conn = sqlite3.connect('nba.db')

reg_raw = pd.read_csv(f"{player}_basic.csv")
reg_raw["game_type"] = "regular"
po_raw = pd.read_csv(f"{player}_pobasic.csv")
po_raw["game_type"] = "playoffs"

raw_all = pd.concat([reg_raw, po_raw], ignore_index=True)
raw_all["slug"] = player

table_exists = conn.execute(
    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='raw_box_scores'"
).fetchone()
if table_exists:
    conn.execute("DELETE FROM raw_box_scores WHERE slug = ?", (player,))
    conn.commit()
raw_all.to_sql("raw_box_scores", conn, if_exists="append", index=False)

conn.executescript(f"""
CREATE TABLE IF NOT EXISTS clean_box_per100 (
    slug TEXT,
    season INTEGER,
    game_type TEXT,
    date TEXT,
    seconds_played INTEGER,
    points REAL,
    assists REAL,
    rebounds REAL,
    steals REAL,
    blocks REAL,
    turnovers REAL,
    game_score REAL
);

DELETE FROM clean_box_per100 WHERE slug = '{player}';

INSERT INTO clean_box_per100
    (slug, season, game_type, date, seconds_played, points, assists, rebounds, steals, blocks, turnovers, game_score)
SELECT g.slug,
       p.season,
       g.game_type,
       g.date,
       g.seconds_played,
       g.points_scored * (48.0 / (g.seconds_played / 60.0)) * (100.0 / p.Pace),
       g.assists * (48.0 / (g.seconds_played / 60.0)) * (100.0 / p.Pace),
       (g.offensive_rebounds + g.defensive_rebounds) * (48.0 / (g.seconds_played / 60.0)) * (100.0 / p.Pace),
       g.steals * (48.0 / (g.seconds_played / 60.0)) * (100.0 / p.Pace),
       g.blocks * (48.0 / (g.seconds_played / 60.0)) * (100.0 / p.Pace),
       g.turnovers * (48.0 / (g.seconds_played / 60.0)) * (100.0 / p.Pace),
       g.game_score
FROM raw_box_scores AS g
JOIN clean_team_pace AS p
  ON g.slug = p.slug
 AND g.date = p.date
WHERE g.slug = '{player}'
  AND g.seconds_played > 0;
""")

print(pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'", conn))
print(pd.read_sql("SELECT * FROM clean_box_per100 LIMIT 5", conn))

conn.commit()
conn.close()
