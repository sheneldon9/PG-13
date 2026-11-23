library(DBI)
con <- dbConnect(RSQLite::SQLite(), "./georgpa01.db")
df <- dbReadTable(con, "georgpa01_box_scores_clean_100")
library(tidyverse)
stat_cols <- c("points", "rebounds", "assists", "steals", "blocks", "turnovers", "game_score")
df_long <- df %>%
  pivot_longer(cols = all_of(stat_cols), names_to = "stat", values_to = "value") %>%
  mutate(stat = factor(stat, levels = stat_cols), season = factor(season))

df %>%
  filter(game_type == "regular") %>%
  group_by(season) %>%
  summarise(games = n(), ppg = mean(points), total = sum(points), .groups = "drop") %>%
  print(n = Inf)

reg <- df_long %>% filter(game_type == "regular")
post <- df_long %>% filter(game_type == "playoffs")
ggplot() +
  geom_boxplot(data = reg, aes(x = season, y = value), width = 0.5, fill = "grey85", outlier.shape = NA) +
  geom_jitter(data = post, aes(x = season, y = value), width = 0.1, size = 2, color = "firebrick", alpha = 0.8) +
  facet_wrap(~ stat, scales = "free_y") +
  labs(title = "PG Basic Stats", x = "Season", y = NULL) +
  theme_minimal()

plots <- df_long %>%
  group_split(season) %>%
  set_names(map_chr(., ~ as.character(.x$season[1]))) %>%
  map(function(d) {ggplot() +
    geom_boxplot(data = filter(d, game_type == "regular"), aes(x = "Regular Season", y = value), width = 0.5, fill = "grey85", outlier.shape = NA) +
    geom_jitter(data = filter(d, game_type == "playoffs"), aes(x = "Playoffs", y = value), width = 0.1, size = 2, color = "firebrick", alpha = 0.8) +
    facet_wrap(~ stat, scales = "free_y") + labs(title = paste("title", d$season[1]), x = NULL, y = NULL) +
    theme_minimal()})
plots[["2024"]]
