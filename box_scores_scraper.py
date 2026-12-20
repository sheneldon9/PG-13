import pandas as pd
import time
from basketball_reference_web_scraper import client
from basketball_reference_web_scraper.errors import InvalidPlayerAndSeason

# Exporting all basic regular and playoff game box scores up to last year (2026)
player = "PLAYER_ID"
reg = []
po = []
start_year = YEAR
for year in range(start_year, 2027):
    try:
        stats_reg = client.regular_season_player_box_scores(player_identifier=f"{player}",
                                                            season_end_year=year)
    except (InvalidPlayerAndSeason, ValueError, AttributeError):
        print(f"No regular season data for {year}")
        continue
    reg.extend(stats_reg)
    time.sleep(5)
    try:
        stats_po = client.playoff_player_box_scores(player_identifier=f"{player}",
                                           season_end_year=year)
    except (InvalidPlayerAndSeason, ValueError):
        print(f"No playoff data for {year}")
        continue
    po.extend(stats_po)
    time.sleep(5)
# Time delay to avoid Basketball-Reference request limit

pd.DataFrame(reg).to_csv(f"{player}_basic.csv", index=False)
pd.DataFrame(po).to_csv(f"{player}_pobasic.csv", index=False)

# Exporting season total advanced stats per year (2026)
adv = []
for year in range(start_year, 2027):
    stats_adv = client.players_advanced_season_totals(season_end_year=year)
    for p in stats_adv:
        if p['slug'] == f'{player}':
            row = dict(p)
            row['season'] = year
            row['team'] = row['team'].value
            adv.append(row)
    time.sleep(5)

pd.DataFrame(adv).to_csv(f"{player}_adv.csv", index=False)
