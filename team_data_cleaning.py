import sqlite3
import pandas as pd

player = "PLAYER_ID"
conn = sqlite3.connect('nba.db')

frames = []
start_year = YEAR
for year in range(start_year, 2027):
    df = pd.read_csv(f"./{player}_team_box/{year}.csv")
    df["slug"] = player
    df["season"] = year
    frames.append(df)
raw_all = pd.concat(frames, ignore_index=True)

table_exists = conn.execute(
    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='raw_team_box'"
).fetchone()
if table_exists:
    conn.execute("DELETE FROM raw_team_box WHERE slug = ?", (player,))
    conn.commit()
raw_all.to_sql("raw_team_box", conn, if_exists="append", index=False)

conn.executescript(f"""
CREATE TABLE IF NOT EXISTS clean_team_pace (
    slug    TEXT,
    season  INTEGER,
    tm      TEXT,
    date    TEXT,
    TmMP    REAL,
    TmPoss  REAL,
    OppPoss REAL,
    Poss    REAL,
    Pace    REAL
);

DELETE FROM clean_team_pace WHERE slug = '{player}';

INSERT INTO clean_team_pace
WITH clean AS (
    SELECT slug,
           season,
           date,
           team_team AS Tm,
           team_minutes_played AS TmMP,
           team_made_field_goals AS TmFG,
           team_attempted_field_goals AS TmFGA,
           team_attempted_free_throws AS TmFTA,
           team_defensive_rebounds AS TmDRB,
           team_offensive_rebounds AS TmORB,
           team_turnovers AS TmTOV,
           opponent_made_field_goals AS OppFG,
           opponent_attempted_field_goals AS OppFGA,
           opponent_attempted_free_throws AS OppFTA,
           opponent_defensive_rebounds AS OppDRB,
           opponent_offensive_rebounds AS OppORB,
           opponent_turnovers AS OppTOV
    FROM raw_team_box
    WHERE slug = '{player}'
),
poss AS (
    SELECT slug,
           season,
           date,
           Tm,
           TmMP,
           TmFGA + 0.4 * TmFTA - 1.07 * (1.0 * TmORB / (TmORB + OppDRB)) * (TmFGA - TmFG) + TmTOV AS TmPoss,
           OppFGA + 0.4 * OppFTA - 1.07 * (1.0 * OppORB / (OppORB + TmDRB)) * (OppFGA - OppFG) + OppTOV AS OppPoss
    FROM clean
)
SELECT slug,
       season,
       Tm,
       date,
       TmMP,
       TmPoss,
       OppPoss,
       0.5 * (TmPoss + OppPoss) AS Poss,
       48.0 * (TmPoss + OppPoss) / (2.0 * (TmMP / 5.0)) AS Pace
FROM poss;
""")

print(pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'", conn))
print(pd.read_sql("SELECT slug, season, COUNT(*) AS games FROM clean_team_pace GROUP BY slug, season", conn))

conn.commit()
conn.close()
