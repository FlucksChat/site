import streamlit as st
import pandas as pd
from datetime import datetime

CALENDAR_FILE, ROSTER_FILE, TRANSFERS_FILE, DB_FILE, RATINGS_FILE, TOURNAMENTS_FILE = "csv/calendar.csv", "csv/roster.csv", "csv/transfers.csv", "csv/matches.csv", "csv/ratings.csv", "csv/tournaments.csv"
from modules.backend import get_last_rating, get_team_tournament_vrs_sum, get_team_current_form, load_game_date


def parse_dt(d):
    try: return datetime.strptime(str(d).strip(), "%d.%m.%Y")
    except: return datetime.min


def profile():
    st.header("👤 Детальный профиль команды")
    df_history, df_r, df_t = pd.read_csv(DB_FILE), pd.read_csv(RATINGS_FILE), pd.read_csv(TOURNAMENTS_FILE)
    if df_history.empty or df_r.empty:
        st.info("История пуста.")
        return

    teams = sorted(pd.unique(df_history[["team_a", "team_b"]].values.ravel("K")))
    target = st.selectbox("Выберите команду для анализа", teams)

    lb_temp = df_r.sort_values(by="rating", ascending=False).reset_index(drop=True)
    matched = lb_temp[lb_temp["team"].str.upper() == target.upper()]
    world_rank = int(matched.index.values[0] + 1) if not matched.empty else "-"

    hist = df_history[(df_history["team_a"].str.upper() == target.upper()) | (df_history["team_b"].str.upper() == target.upper())].sort_index(ascending=False)
    wins = sum(1 for _, r in hist.iterrows() if (r["team_a"].upper() == target.upper() and r["p"] == 1) or (r["team_b"].upper() == target.upper() and r["p"] == 0))
    winrate = round((wins / len(hist)) * 100, 1) if len(hist) > 0 else 0

    cur_streak, max_streak = 0, 0
    for _, r in hist.iloc[::-1].iterrows():
        if (r["team_a"].upper() == target.upper() and r["p"] == 1) or (r["team_b"].upper() == target.upper() and r["p"] == 0):
            cur_streak += 1
            if cur_streak > max_streak: max_streak = cur_streak
        else:
            cur_streak = 0

    top_css = """<style>
    *{box-sizing:border-box}
    .prof-top{background:linear-gradient(145deg,#1a2138 0%,#131829 100%);border:1px solid #2a3350;border-radius:12px;padding:18px 20px;font-family:Arial,sans-serif;margin-bottom:18px}
    .prof-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:14px;padding-bottom:12px;border-bottom:1px solid #2a3350}
    .prof-title{color:#fff;font-size:20px;font-weight:800;letter-spacing:.3px}
    .prof-rank{background:#0f1420;border:1px solid #2a3350;border-radius:6px;padding:5px 12px;color:#e4ae39;font-weight:800;font-size:13px}
    .stats-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}
    .stat-box{background:#0f1420;border:1px solid #2a3350;border-radius:8px;padding:10px 8px;text-align:center}
    .stat-lbl{color:#728299;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;margin-bottom:6px}
    .stat-val{color:#fff;font-size:18px;font-weight:800;line-height:1}
    .vrs{color:#28a745}
    @media (max-width:640px){
      .prof-title{font-size:16px}
      .stats-grid{grid-template-columns:repeat(3,1fr);gap:8px}
      .stat-box{padding:8px 6px}
      .stat-lbl{font-size:9px;margin-bottom:4px}
      .stat-val{font-size:15px}
    }
    </style>"""

    top_html = top_css + f'''<div class="prof-top">
      <div class="prof-head"><div class="prof-title">{target}</div><div class="prof-rank">#{world_rank} WORLD</div></div>
      <div class="stats-grid">
        <div class="stat-box"><div class="stat-lbl">VRS</div><div class="stat-val vrs">{get_last_rating(target)}</div></div>
        <div class="stat-box"><div class="stat-lbl">Винрейт</div><div class="stat-val">{winrate}%</div></div>
        <div class="stat-box"><div class="stat-lbl">Матчей</div><div class="stat-val">{len(hist)}</div></div>
        <div class="stat-box"><div class="stat-lbl">Стрик</div><div class="stat-val">{cur_streak}W</div></div>
        <div class="stat-box"><div class="stat-lbl">Макс</div><div class="stat-val">{max_streak}W</div></div>
      </div>
    </div>'''
    st.components.v1.html(top_html, height=220)

    # Оставили только 5 вкладок
    prof_tab1, prof_tab2, prof_tab3, prof_tab4, prof_tab5 = st.tabs(["🎮 Matches", "📅 Events", "🏆 Achievements", "Roster", "🗺️ Maps"])

    def get_badge_info(t_name, t_champion):
        t_m = hist[hist["tournament_name"] == t_name]
        if t_m.empty: return "", ""
        stages = t_m["stage_name"].astype(str).str.lower().values
        if t_champion == target.upper(): return "badge-1st", "🏆 1st"
        if "final" in stages: return "badge-2nd", "🥈 2nd"
        if "3rd-place" in stages:
            l_3rd = t_m[t_m["stage_name"].astype(str).str.lower() == "3rd-place"].iloc[0]
            is_3rd_win = (str(l_3rd["team_a"]).upper() == target.upper() and l_3rd["p"] == 1) or (str(l_3rd["team_b"]).upper() == target.upper() and l_3rd["p"] == 0)
            return ("badge-3rd", "🥉 3rd") if is_3rd_win else ("badge-4th", "🏅 4th")
        if "semi-final" in stages: return "badge-4th", "🏅 3-4th"
        if "quarter-final" in stages: return "badge-4th", "🏅 5-8th"
        return "", ""

    box_style = '''<style>
    *{box-sizing:border-box}
    .hltv-box{background:#171d2c;border:1px solid #262f4c;border-radius:10px;padding:8px 14px;font-family:Arial,sans-serif;display:flex;flex-direction:column;gap:2px}
    .hltv-row{display:flex;justify-content:space-between;align-items:center;padding:9px 0;border-bottom:1px solid #222b3e}
    .hltv-row:last-child{border-bottom:none}
    .hltv-t-name{color:#fff;font-size:13px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .hltv-vrs{font-size:11px;font-weight:700;margin-left:auto;margin-right:12px}
    .hltv-badge{font-size:11px;font-weight:700;padding:3px 10px;border-radius:4px;min-width:64px;text-align:center}
    .badge-1st{background:#e4ae39;color:#000}
    .badge-2nd{background:#6c757d;color:#fff}
    .badge-3rd{background:#cd7f32;color:#fff}
    .badge-4th{background:#2b354a;color:#a0aec0}
    </style>'''

    with prof_tab1:
        st.write("### Последние матчи")
        cur_date_str = load_game_date().strftime("%d.%m.%Y")
        _, m_c, w_c, fat_val = get_team_current_form(target, cur_date_str)
        if fat_val < 1.0:
            st.warning(f"⚠️ **Усталость:** сила команды снижена на **{round((1.0 - fat_val) * 100)}%** из-за плотного графика за 14 дней.")
        else:
            st.success("🔋 Команда полна сил. График матчей за 14 дней в норме.")

        cards_css = """<style>
        *{box-sizing:border-box}
        .mm-wrap{font-family:Arial,sans-serif;display:flex;flex-direction:column;gap:6px}
        .mm-row{background:#171d2c;border:1px solid #262f4c;border-radius:8px;padding:10px 14px;border-left:3px solid #262f4c;display:flex;flex-direction:column;gap:8px}
        .mm-row.win{border-left-color:#28a745}
        .mm-row.lose{border-left-color:#dc3545}
        .mm-main{display:grid;grid-template-columns:90px 1fr 54px 1fr 70px;gap:10px;align-items:center}
        .mm-date{color:#a0aec0;font-size:11px;font-weight:600}
        .mm-tourn{color:#5a6a85;font-size:10px;margin-top:2px}
        .mm-team{font-weight:700;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
        .mm-team.win{color:#fff}
        .mm-team.lose{color:#728299;font-weight:600}
        .mm-score{color:#e5e9f0;font-size:12px;font-weight:800;text-align:center;background:#0f1420;padding:3px 0;border-radius:4px;border:1px solid #262f4c}
        .mm-vrs{font-size:11px;font-weight:700;text-align:right}
        .mm-vrs.pos{color:#28a745}
        .mm-vrs.neg{color:#dc3545}
        .mm-vrs.zero{color:#728299}
        
        /* Стили для карт */
        .mm-maps{display:flex;gap:6px;flex-wrap:wrap; border-top: 1px solid #222b3e; padding-top: 8px;}
        .mm-map-tag{font-size:11px;font-weight:700;padding:2px 8px;border-radius:4px;display:flex;align-items:center;gap:5px;background:#0f1420;border:1px solid #262f4c;color:#a0aec0;}
        .mm-map-tag.win{border-color:#1a472a;background:#172c1d;}
        .mm-map-tag.lose{border-color:#4a1f26;background:#2a1316;}
        .mm-map-res{font-size:10px;font-weight:900;}
        .mm-map-res.win{color:#28a745;}
        .mm-map-res.lose{color:#dc3545;}
        .mm-map-name{color:#e5e9f0;}
        
        .mm-pick { background: #e4ae39; color: #000; font-size: 9px; font-weight: 900; padding: 1px 4px; border-radius: 3px; margin-left: 4px; }
        .mm-decider { background: #4a5568; color: #fff; font-size: 9px; font-weight: 900; padding: 1px 4px; border-radius: 3px; margin-left: 4px; }

        @media (max-width:640px){
          .mm-main{grid-template-columns:1fr auto 1fr;grid-template-areas:"a s b" "t t t";gap:6px 8px}
          .mm-main .mm-team-a{grid-area:a}
          .mm-main .mm-team-b{grid-area:b;text-align:right}
          .mm-main .mm-score{grid-area:s;min-width:42px}
          .mm-main .mm-date{grid-area:t;font-size:10px}
          .mm-main .mm-vrs{grid-area:t;text-align:right;font-size:10px}
        }
        </style>"""
        
        mm_html = cards_css + '<div class="mm-wrap">'
        for _, r in hist.iterrows():
            is_a = str(r["team_a"]).upper() == target.upper()
            won = (is_a and int(r["p"]) == 1) or (not is_a and int(r["p"]) == 0)
            row_cls = "mm-row win" if won else "mm-row lose"
            a_cls = "mm-team win" if int(r["p"]) == 1 else "mm-team lose"
            b_cls = "mm-team win" if int(r["p"]) == 0 else "mm-team lose"
            pts = int(r["change_a"]) if is_a else int(r["change_b"])
            vrs_cls = "mm-vrs pos" if pts > 0 else ("mm-vrs neg" if pts < 0 else "mm-vrs zero")
            vrs_s = f"+{pts}" if pts > 0 else str(pts)
            m_date = str(r.get("date", "-"))
            t_n = str(r.get("tournament_name", "Без турнира"))
            s_n = str(r.get("stage_name", "МАТЧ")).upper()
            
            # Карты
            maps_played = []
            for mc, wc in [("map1", "map1_winner"), ("map2", "map2_winner"), ("map3", "map3_winner"), ("map4", "map4_winner"), ("map5", "map5_winner")]:
                if mc in r and pd.notna(r[mc]) and str(r[mc]).strip() not in ("", "Нет", "None"):
                    m_name = str(r[mc]).strip()
                    w_team = str(r[wc])
                    
                    if w_team.upper() == target.upper():
                        res_cls, res_txt = "win", "W"
                    else:
                        res_cls, res_txt = "lose", "L"
                    
                    maps_played.append({"name": m_name, "res_cls": res_cls, "res_txt": res_txt})
            
            m_tags = []
            for i, mp in enumerate(maps_played):
                pick_by = None
                is_decider = False

                if len(maps_played) == 1:
                    is_decider = True
                elif len(maps_played) <= 3:
                    if i == 0: pick_by = "A"
                    elif i == 1: pick_by = "B"
                    elif i == 2: is_decider = True
                else:
                    if i == 0: pick_by = "A"
                    elif i == 1: pick_by = "B"
                    elif i == 2: pick_by = "A"
                    elif i == 3: pick_by = "B"
                    elif i == 4: is_decider = True

                tag_html = ''
                if is_decider:
                    tag_html = '<span class="mm-decider">D</span>'
                elif pick_by == "A":
                    if str(r["team_a"]).upper() == target.upper():
                        tag_html = '<span class="mm-pick">P</span>'
                elif pick_by == "B":
                    if str(r["team_b"]).upper() == target.upper():
                        tag_html = '<span class="mm-pick">P</span>'
                    
                m_tags.append(f'<div class="mm-map-tag {mp["res_cls"]}"><span class="mm-map-res {mp["res_cls"]}">{mp["res_txt"]}</span><span class="mm-map-name">{mp["name"]}</span>{tag_html}</div>')
            
            maps_html = ""
            if m_tags:
                maps_html = f'<div class="mm-maps">{"".join(m_tags)}</div>'

            mm_html += f'''<div class="{row_cls}">
              <div class="mm-main">
                <div class="mm-date">{m_date}<div class="mm-tourn">{t_n} · {s_n}</div></div>
                <div class="{a_cls} mm-team-a">{r["team_a"]}</div>
                <div class="mm-score">{int(r["score_a"])}:{int(r["score_b"])}</div>
                <div class="{b_cls} mm-team-b">{r["team_b"]}</div>
                <div class="{vrs_cls} mm-vrs">{vrs_s}</div>
              </div>
              {maps_html}
            </div>'''
        mm_html += '</div>'
        # Высоту увеличиваем, так как добавились карты
        st.components.v1.html(mm_html, height=len(hist) * 95 + 60, scrolling=True)

    with prof_tab2:
        st.write("### Все сыгранные турниры")
        e_h, c = "", 0
        if not df_t.empty and "Статус" in df_t.columns:
            for _, r in df_t[df_t["Статус"] == "Прошедшие турниры"].iloc[::-1].iterrows():
                t_n = r["Название"]
                if hist[hist["tournament_name"] == t_n].empty: continue
                b_c, b_t = get_badge_info(t_n, str(r.get("Чемпион", "")).upper())
                v_s, v_co = get_team_tournament_vrs_sum(target, t_n)
                e_h += f'<div class="hltv-row"><div class="hltv-t-name">🔹 {t_n}</div><span class="hltv-vrs" style="color:{v_co};">{v_s}</span><div class="hltv-badge {b_c}">{b_t or "Участник"}</div></div>'
                c += 1
            if e_h: st.components.v1.html(f'{box_style}<div class="hltv-box">{e_h}</div>', height=c * 40 + 60, scrolling=True)
            else: st.info("Команда еще не участвовала в завершенных турнирах.")

    with prof_tab3:
        st.write("### Достижения и трофеи (Топ-4)")
        t_h, a_c = "", 0
        if not df_t.empty and "Статус" in df_t.columns:
            for _, r in df_t[df_t["Статус"] == "Прошедшие турниры"].iloc[::-1].iterrows():
                t_n = r["Название"]
                if hist[hist["tournament_name"] == t_n].empty: continue
                b_c, b_t = get_badge_info(t_n, str(r.get("Чемпион", "")).upper())
                if b_t:
                    v_s, v_co = get_team_tournament_vrs_sum(target, t_n)
                    t_h += f'<div class="hltv-row"><div class="hltv-t-name">🏆 {t_n}</div><span class="hltv-vrs" style="color:{v_co};">{v_s}</span><div class="hltv-badge {b_c}">{b_t}</div></div>'
                    a_c += 1
            if t_h: st.components.v1.html(f'{box_style}<div class="hltv-box">{t_h}</div>', height=a_c * 40 + 60, scrolling=True)
            else: st.info("У команды пока нет зафиксированных призовых мест.")

    with prof_tab4:
        roster = pd.read_csv(ROSTER_FILE)
        team_roster = roster[roster["team"].str.upper() == target.upper()]
        if team_roster.empty:
            st.info("Состав не найден")
        else:
            main = team_roster[team_roster["status"] == "main"]
            coach = team_roster[team_roster["status"] == "coach"]
            bench = team_roster[team_roster["status"].str.contains("bench", na=False)]

            ros_css = """<style>
            *{box-sizing:border-box}
            .ros-wrap{background:#171d2c;border:1px solid #262f4c;border-radius:10px;padding:14px;font-family:Arial,sans-serif}
            .ros-title{color:#728299;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;margin:6px 4px 6px}
            .ros-row{display:flex;justify-content:space-between;align-items:center;padding:10px 12px;border-radius:6px;margin-bottom:4px;background:#0f1420;border-left:3px solid #262f4c}
            .ros-row.coach{border-left-color:#1f6feb}
            .ros-row.starter{border-left-color:#28a745}
            .ros-row.bench{border-left-color:#6b4f2a}
            .ros-name{color:#fff;font-weight:700;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
            .ros-badge{padding:3px 10px;border-radius:5px;font-size:10px;font-weight:800;letter-spacing:.3px}
            .b-coach{background:#1f6feb;color:#fff}
            .b-starter{background:#1a472a;color:#4ade80}
            .b-bench{background:#3a2a15;color:#f0a55a}
            @media (max-width:640px){
              .ros-name{font-size:12px}
              .ros-row{padding:8px 10px}
            }
            </style>"""

            ros_html = ros_css + '<div class="ros-wrap">'
            ros_html += '<div class="ros-title">🧠 Coach</div>'
            if coach.empty: ros_html += '<div style="color:#5a6a85;font-size:12px;padding:8px 12px;">Нет тренера</div>'
            else:
                for _, p in coach.iterrows():
                    ros_html += f'<div class="ros-row coach"><div class="ros-name">{p["player"]}</div><div class="ros-badge b-coach">COACH</div></div>'
            ros_html += '<div class="ros-title">🟢 Players</div>'
            if main.empty and bench.empty: ros_html += '<div style="color:#5a6a85;font-size:12px;padding:8px 12px;">Нет игроков</div>'
            else:
                for _, p in main.iterrows():
                    ros_html += f'<div class="ros-row starter"><div class="ros-name">{p["player"]}</div><div class="ros-badge b-starter">STARTER</div></div>'
                for _, p in bench.iterrows():
                    label = "BENCHED" if p["status"] == "bench" else "BENCH"
                    ros_html += f'<div class="ros-row bench"><div class="ros-name">{p["player"]}</div><div class="ros-badge b-bench">{label}</div></div>'
            ros_html += '</div>'
            st.components.v1.html(ros_html, height=(len(coach) + len(main) + len(bench)) * 48 + 150, scrolling=True)

    with prof_tab5:
        st.write("### 📊 Статистика команды по картам")
        maps_pool = ["Mirage", "Dust2", "Ancient", "Anubis", "Inferno"]
        t_upper = target.upper()
        all_maps_stats, all_matches_by_map = [], {m: [] for m in maps_pool}
        for map_name in maps_pool:
            m_upper = map_name.upper()
            games, wins, matches_list = 0, 0, []
            for _, row in df_history.iterrows():
                is_a = str(row["team_a"]).upper() == t_upper
                is_b = str(row["team_b"]).upper() == t_upper
                if not (is_a or is_b): continue
                played, won = False, False
                for mc, wc in [("map1", "map1_winner"), ("map2", "map2_winner"), ("map3", "map3_winner")]:
                    if mc in row and str(row[mc]).upper() == m_upper:
                        played = True
                        if wc in row and str(row[wc]).upper() == t_upper: won = True
                if played:
                    games += 1
                    if won: wins += 1
                    pts = int(row["change_a"]) if is_a else int(row["change_b"])
                    matches_list.append({
                        "Дата": str(row.get("date", "")),
                        "Турнир": row.get("tournament_name", "Без турнира"),
                        "Соперник": row["team_b"] if is_a else row["team_a"],
                        "Результат карты": "ПОБЕДА" if won else "ПОРАЖЕНИЕ",
                        "Изменение VRS": f"+{pts}" if pts > 0 else f"{pts}",
                        "_dt": parse_dt(row.get("date", "")),
                    })
            matches_list.sort(key=lambda x: x["_dt"], reverse=True)
            for m in matches_list: m.pop("_dt", None)
            wr = round((wins / games) * 100, 1) if games else 0
            all_maps_stats.append({"Карта": map_name, "Игр": games, "Побед": wins, "Поражений": games - wins, "Винрейт": wr})
            all_matches_by_map[map_name] = matches_list

        def wc(wr, g):
            if g == 0: return "#3a4568"
            if wr >= 60: return "#28a745"
            if wr >= 40: return "#ffc107"
            return "#dc3545"

        card_css = """<style>
        *{box-sizing:border-box}
        .maps-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px;margin-bottom:20px;font-family:Arial,sans-serif}
        .map-card{background:linear-gradient(145deg,#1a2138 0%,#131829 100%);border:1px solid #2a3350;border-radius:10px;padding:16px 18px}
        .map-card:hover{border-color:#3a4568}
        .map-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}
        .map-name{color:#fff;font-size:17px;font-weight:700;letter-spacing:.3px}
        .map-games{color:#728299;font-size:11px;font-weight:600;background:#0f1420;padding:3px 8px;border-radius:5px}
        .wr-block{display:flex;align-items:baseline;gap:8px;margin-bottom:10px}
        .wr-value{font-size:28px;font-weight:800;line-height:1}
        .wr-label{color:#728299;font-size:11px;text-transform:uppercase;font-weight:700;letter-spacing:.5px}
        .wr-bar{height:6px;background:#0f1420;border-radius:3px;overflow:hidden;margin-bottom:12px}
        .wr-bar-fill{height:100%;border-radius:3px}
        .wl-row{display:flex;justify-content:space-between;font-size:12px}
        .wl-item{display:flex;align-items:center;gap:5px}
        .wl-dot{width:7px;height:7px;border-radius:50%;display:inline-block}
        .dot-win{background:#28a745}.dot-loss{background:#dc3545}
        .wl-label{color:#728299}.wl-num{color:#fff;font-weight:700}
        .no-data{color:#5a6a85;font-size:12px;font-style:italic}
        @media (max-width:640px){
          .maps-grid{grid-template-columns:1fr;gap:10px}
          .map-card{padding:12px 14px}
          .map-name{font-size:15px}
          .wr-value{font-size:22px}
        }
        </style>"""
        sorted_maps = sorted(all_maps_stats, key=lambda x: x["Игр"], reverse=True)
        cards_html = card_css + '<div class="maps-grid">'
        for m in sorted_maps:
            wr, games, color = m["Винрейт"], m["Игр"], wc(m["Винрейт"], m["Игр"])
            if games == 0:
                cards_html += f'<div class="map-card"><div class="map-header"><div class="map-name">{m["Карта"]}</div><div class="map-games">0 игр</div></div><div class="no-data">Нет сыгранных матчей</div></div>'
            else:
                cards_html += f'''<div class="map-card"><div class="map-header"><div class="map-name">{m["Карта"]}</div><div class="map-games">{games} игр</div></div>
                <div class="wr-block"><div class="wr-value" style="color:{color};">{wr}%</div><div class="wr-label">Winrate</div></div>
                <div class="wr-bar"><div class="wr-bar-fill" style="width:{int(wr)}%;background:{color};"></div></div>
                <div class="wl-row"><div class="wl-item"><span class="wl-dot dot-win"></span><span class="wl-label">Победы:</span><span class="wl-num">{m["Побед"]}</span></div>
                <div class="wl-item"><span class="wl-dot dot-loss"></span><span class="wl-label">Поражения:</span><span class="wl-num">{m["Поражений"]}</span></div></div></div>'''
        cards_html += '</div>'
        st.components.v1.html(cards_html, height=len(sorted_maps) * 260 + 60)

        st.write("---")
        st.write("### 🎮 История матчей по карте")
        sel_map = st.selectbox("Выберите карту", maps_pool, key="prof_map_sel")
        mm = all_matches_by_map.get(sel_map, [])
        if mm:
            dfm = pd.DataFrame(mm)
            def color_res(v):
                return 'background-color:rgba(40,167,69,.15);color:#28a745;font-weight:bold;' if v == "ПОБЕДА" else 'background-color:rgba(220,53,69,.15);color:#dc3545;font-weight:bold;'
            def color_v(v):
                try: n = int(str(v).replace("+", ""))
                except: return ""
                if n > 0: return "color:#28a745;font-weight:bold;"
                if n < 0: return "color:#dc3545;font-weight:bold;"
                return "color:#728299;"
            st.dataframe(dfm.style.map(color_res, subset=["Результат карты"]).map(color_v, subset=["Изменение VRS"]), use_container_width=True, hide_index=True)
        else:
            st.caption(f"На карте {sel_map} матчей не зафиксировано.")