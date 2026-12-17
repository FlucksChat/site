import pandas as pd
import os
from datetime import datetime

BRACKETS_FILE, CALENDAR_FILE, ROSTER_FILE, TRANSFERS_FILE, DB_FILE, RATINGS_FILE, TOURNAMENTS_FILE = "csv/setka.csv", "csv/calendar.csv", "csv/roster.csv", "csv/transfers.csv", "csv/matches.csv", "csv/ratings.csv", "csv/tournaments.csv"


def init_databases():
    if not os.path.exists(BRACKETS_FILE):
        pd.DataFrame(columns=["bracket_name", "size", "teams_list", "slots_data"]).to_csv(BRACKETS_FILE, index=False)
    if not os.path.exists(ROSTER_FILE):
        pd.DataFrame(columns=["player", "team", "role", "status"]).to_csv(ROSTER_FILE, index=False)
    if not os.path.exists(TRANSFERS_FILE):
        pd.DataFrame(columns=["игрок", "от", "куда"]).to_csv(TRANSFERS_FILE, index=False)
    if not os.path.exists(DB_FILE):
        pd.DataFrame(columns=["date", "tournament_name", "stage_name", "team_a", "team_b", "score_a", "score_b", "k", "p", "change_a", "change_b", "old_r_a", "old_r_b", "new_r_a", "new_r_b"]).to_csv(DB_FILE, index=False)
    if not os.path.exists(RATINGS_FILE):
        pd.DataFrame(columns=["team", "rating"]).to_csv(RATINGS_FILE, index=False)
    if not os.path.exists(TOURNAMENTS_FILE):
        pd.DataFrame([
            {"Название": "IEM Cologne Major 2026", "Тип": "Major", "Статус": "Ближайшие турниры", "Чемпион": "ТBD (В процессе)"},
            {"Название": "BLAST Bounty Summer 2026", "Тип": "Тир-1 турнир", "Статус": "Ближайшие турниры", "Чемпион": "ТBD (В процессе)"},
            {"Название": "CS Asia Championships 2026", "Тип": "ПредMajor (Вариант 2)", "Статус": "Прошедшие турниры", "Чемпион": "LEGACY"}
        ]).to_csv(TOURNAMENTS_FILE, index=False)


def norm_team(x):
    return str(x).strip().upper()


def get_recency_multiplier(match_date_str, current_game_date):
    match_date = datetime.strptime(str(match_date_str).strip(), "%d.%m.%Y")
    days_passed = (current_game_date - match_date).days
    if days_passed <= 0:
        return 1.0
    elif days_passed >= 180:
        return 0.0
    else:
        return round(1.0 - (days_passed / 180), 2)


def get_team_tournament_vrs_sum(team_name, tournament_name):
    if not os.path.exists(DB_FILE): return 0, "#a0aec0"
    df = pd.read_csv(DB_FILE)
    if df.empty: return 0, "#a0aec0"
    t_df = df[df["tournament_name"] == tournament_name]
    team_upper = team_name.upper()
    total_change = 0
    played = False
    for _, r in t_df.iterrows():
        if str(r["team_a"]).upper() == team_upper:
            total_change += int(r.get("change_a", 0))
            played = True
        elif str(r["team_b"]).upper() == team_upper:
            total_change += int(r.get("change_b", 0))
            played = True
    if not played: return 0, "#a0aec0"
    if total_change > 0: return f"+{total_change}", "#28a745"
    elif total_change < 0: return f"{total_change}", "#dc3545"
    else: return "0", "#728299"


def get_ratings_on_date(target_date_obj):
    if not os.path.exists(DB_FILE): return pd.DataFrame(columns=["team", "rating"])
    df_matches = pd.read_csv(DB_FILE)
    if df_matches.empty: return pd.DataFrame(columns=["team", "rating"])
    df_matches["match_date_parsed"] = pd.to_datetime(df_matches["date"], format="%d.%m.%Y")
    df_matches = df_matches[df_matches["match_date_parsed"] <= pd.to_datetime(target_date_obj)].sort_values("match_date_parsed")
    ratings_dict = {}

    def get_rating_fast(t):
        return ratings_dict.get(t.upper(), 0)

    for _, row in df_matches.iterrows():
        ta, tb = str(row["team_a"]).upper(), str(row["team_b"]).upper()
        p = int(row["p"])
        stage_type = str(row["stage_name"])
        recency_mod = get_recency_multiplier(str(row["date"]), target_date_obj)
        final_k = round(float(row["k"]) * recency_mod, 2)
        old_ra, old_rb = get_rating_fast(ta), get_rating_fast(tb)
        ca, cb = calculate_vrs_real(old_ra, old_rb, final_k, p, stage_type, score_a=int(row["score_a"]), score_b=int(row["score_b"]))
        ratings_dict[ta] = max(0, old_ra + ca)
        ratings_dict[tb] = max(0, old_rb + cb)
    df_new = pd.DataFrame([{"team": t, "rating": r} for t, r in ratings_dict.items()])
    if not df_new.empty:
        df_new = df_new.sort_values("rating", ascending=False).reset_index(drop=True)
    return df_new


def get_team_current_form(team_name, current_date_str, days=90):
    if not os.path.exists(DB_FILE): return 1.0, 0, 0, 1.0
    df = pd.read_csv(DB_FILE)
    if df.empty: return 1.0, 0, 0, 1.0
    df["dt"] = pd.to_datetime(df["date"], format="%d.%m.%Y")
    c_date = pd.to_datetime(current_date_str, format="%d.%m.%Y")
    start_date = c_date - pd.Timedelta(days=days)
    df_60 = df[(df["dt"] >= start_date) & (df["dt"] <= c_date)]
    t_upper = team_name.upper()
    m_count, w_count, total_opp_rating = 0, 0, 0
    for _, r in df_60.iterrows():
        is_a = str(r["team_a"]).upper() == t_upper
        is_b = str(r["team_b"]).upper() == t_upper
        if not (is_a or is_b): continue
        m_count += 1
        p = int(r["p"])
        if (is_a and p == 1) or (is_b and p == 0):
            w_count += 1
            opp_r = int(r["old_r_b"]) if is_a else int(r["old_r_a"])
            total_opp_rating += max(10, opp_r)
    start_fatigue = c_date - pd.Timedelta(days=14)
    df_14 = df[(df["dt"] >= start_fatigue) & (df["dt"] <= c_date)]
    recent = sum(1 for _, r in df_14.iterrows() if str(r["team_a"]).upper() == t_upper or str(r["team_b"]).upper() == t_upper)
    fatigue_penalty = 1.0
    if recent > 5:
        overload = recent - 5
        fatigue_penalty = max(0.65, 1.0 - (overload * 0.05))
    if m_count == 0: return 1.0, 0, 0, fatigue_penalty
    win_rate = w_count / m_count
    avg_opp_multiplier = 1.0
    if w_count > 0:
        avg_opp_r = total_opp_rating / w_count
        avg_opp_multiplier = 1.0 + (min(600, avg_opp_r) / 1200)
    form_index = (0.5 + win_rate) * avg_opp_multiplier
    return max(0.6, min(1.8, form_index)), m_count, w_count, fatigue_penalty


def recalculate_vrs_ratings():
    if not os.path.exists(DB_FILE): return
    df = pd.read_csv(DB_FILE)
    if df.empty: return
    current_date_obj = load_game_date()
    ratings_dict = {}

    def get_rating_fast(t):
        return ratings_dict.get(t.upper(), 0)

    for idx, row in df.iterrows():
        ta, tb = str(row["team_a"]).upper(), str(row["team_b"]).upper()
        p = int(row["p"])
        stage_type = str(row["stage_name"])
        recency_mod = get_recency_multiplier(str(row["date"]), current_date_obj)
        final_k = round(float(row["k"]) * recency_mod, 2)
        old_ra, old_rb = get_rating_fast(ta), get_rating_fast(tb)
        ca, cb = calculate_vrs_real(old_ra, old_rb, final_k, p, stage_type, score_a=int(row["score_a"]), score_b=int(row["score_b"]))
        new_ra, new_rb = max(0, old_ra + ca), max(0, old_rb + cb)
        ratings_dict[ta] = new_ra
        ratings_dict[tb] = new_rb
        df.at[idx, "old_r_a"] = old_ra
        df.at[idx, "old_r_b"] = old_rb
        df.at[idx, "change_a"] = ca
        df.at[idx, "change_b"] = cb
        df.at[idx, "new_r_a"] = new_ra
        df.at[idx, "new_r_b"] = new_rb
    df.to_csv(DB_FILE, index=False)
    df_new = pd.DataFrame([{"team": t, "rating": r} for t, r in ratings_dict.items()])
    if not df_new.empty:
        df_new = df_new.sort_values("rating", ascending=False).reset_index(drop=True)
    df_new.to_csv(RATINGS_FILE, index=False)


def load_game_date():
    if not os.path.exists(CALENDAR_FILE):
        today = datetime.today().strftime("%d.%m.%Y")
        pd.DataFrame({"game_date": [today]}).to_csv(CALENDAR_FILE, index=False)
    df = pd.read_csv(CALENDAR_FILE)
    return datetime.strptime(df.loc[0, "game_date"], "%d.%m.%Y")


def save_game_date(date_obj):
    pd.DataFrame({"game_date": [date_obj.strftime("%d.%m.%Y")]}).to_csv(CALENDAR_FILE, index=False)


def apply_transfer(player, from_team, to_team, role):
    roster = pd.read_csv(ROSTER_FILE)
    from_team = norm_team(from_team)
    to_team = norm_team(to_team)
    player = str(player).strip()
    roster = roster[roster["player"] != player]
    if from_team == "NONE" and to_team != "NONE":
        roster = pd.concat([roster, pd.DataFrame([{"player": player, "team": to_team, "status": role}])], ignore_index=True)
    elif from_team != "NONE" and to_team == "NONE":
        roster = pd.concat([roster, pd.DataFrame([{"player": player, "team": "NONE", "status": "free_agent"}])], ignore_index=True)
    else:
        roster = pd.concat([roster, pd.DataFrame([{"player": player, "team": to_team, "status": role}])], ignore_index=True)
    roster.to_csv(ROSTER_FILE, index=False)


def get_last_rating(team_name):
    if not os.path.exists(RATINGS_FILE): return 0
    df_r = pd.read_csv(RATINGS_FILE)
    if df_r.empty: return 0
    row = df_r[df_r["team"].str.upper() == team_name.upper()]
    return 0 if row.empty else max(0, int(row.iloc[0]["rating"]))


def update_team_rating(team_name, new_rating):
    df_r = pd.read_csv(RATINGS_FILE)
    name_upper = team_name.upper()
    if name_upper in df_r["team"].str.upper().values:
        df_r.loc[df_r["team"].str.upper() == name_upper, "rating"] = int(new_rating)
    else:
        df_r = pd.concat([df_r, pd.DataFrame([{"team": name_upper, "rating": int(new_rating)}])], ignore_index=True)
    df_r.to_csv(RATINGS_FILE, index=False)


def calculate_vrs_real(rating_a, rating_b, k, p, stage_name, score_a=2, score_b=0):
    if rating_a == 0 and rating_b == 0:
        expected_a = 0.5
    else:
        expected_a = 1 / (1 + 10 ** ((rating_b - rating_a) / 400))
    expected_b = 1.0 - expected_a
    is_playoff = str(stage_name).lower() in ["quarter-final", "semi-final", "playoff", "3rd-place", "final"]
    stage_mult = 32 * k if is_playoff else 24 * k
    sa, sb = int(score_a), int(score_b)
    map_mod = 1.0 if sb == 0 else 0.8
    map_penalty_mod = 1.0 if sb == 0 else 0.7
    part_bonus_a = int(round(min(8, max(0, rating_b) * k / 150)))
    part_bonus_b = int(round(min(8, max(0, rating_a) * k / 150)))
    if p == 1:
        ch_a = int(round(72 * k * expected_b * map_mod))
        ch_b = -int(round(stage_mult * expected_b * map_penalty_mod))
        change_a = ch_a - part_bonus_a
        change_b = ch_b + part_bonus_b
    else:
        ch_b = int(round(72 * k * expected_a * map_mod))
        ch_a = -int(round(stage_mult * expected_a * map_penalty_mod))
        change_b = ch_b - part_bonus_b
        change_a = ch_a + part_bonus_a
    change_a = max(-25, min(45, change_a))
    change_b = max(-25, min(45, change_b))
    return (int(change_a), int(change_b))


def apply_decay(decay_percent=5):
    df_r = pd.read_csv(RATINGS_FILE)
    df_r["rating"] = df_r["rating"].apply(lambda r: max(0, int(round(r * (1 - decay_percent / 100)))))
    df_r.to_csv(RATINGS_FILE, index=False)


init_databases()
try:
    df_check = pd.read_csv(DB_FILE)
    if "score_a" not in df_check.columns: df_check.insert(4, "score_a", 0)
    if "score_b" not in df_check.columns: df_check.insert(5, "score_b", 0)
    df_check.to_csv(DB_FILE, index=False)
except:
    pass