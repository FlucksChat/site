import streamlit as st
import pandas as pd
import os
from datetime import datetime, timedelta

CALENDAR_FILE, ROSTER_FILE, TRANSFERS_FILE, DB_FILE, RATINGS_FILE, TOURNAMENTS_FILE = "csv/calendar.csv", "csv/roster.csv", "csv/transfers.csv", "csv/matches.csv", "csv/ratings.csv", "csv/tournaments.csv"
from modules.backend import get_last_rating, load_game_date, recalculate_vrs_ratings, save_game_date, get_team_current_form, get_ratings_on_date, apply_transfer


def render_admin_page():
    st.header("⚙️ Администрирование")
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["📅 Календарь", "❌ Отмена матча", "🔄 Трансферы", "🏆 Турниры", "📊 Рейтинг", "🧠 Симулятор"])

    with tab1:
        st.subheader("📅 Игровой календарь")
        game_date = load_game_date()
        st.markdown(f"### Текущая игровая дата: **{game_date.strftime('%d.%m.%Y')}**")
        c1, c2, c3 = st.columns([1, 2, 1])
        with c1:
            if st.button("⬅ Предыдущий день", use_container_width=True):
                save_game_date(game_date - timedelta(days=1))
                st.rerun()
        with c3:
            if st.button("Следующий день ➡", use_container_width=True):
                new_date = game_date + timedelta(days=1)
                save_game_date(new_date)
                recalculate_vrs_ratings()
                st.rerun()
        st.divider()
        new_date = st.date_input("Установить игровую дату", value=game_date.date())
        if st.button("💾 Сохранить дату", use_container_width=True):
            save_game_date(datetime.combine(new_date, datetime.min.time()))
            st.success("Игровая дата обновлена.")
            st.rerun()

    with tab2:
        st.subheader("❌ Откат последнего матча")
        st.caption("Удаляет последнюю строку из matches.csv и восстанавливает рейтинги команд из old_r_a / old_r_b.")
        if st.button("🗑 Удалить самый последний матч", use_container_width=True):
            if not os.path.exists(DB_FILE):
                st.error("Файл базы не найден.")
            else:
                df_m = pd.read_csv(DB_FILE)
                if df_m.empty:
                    st.warning("Матчей нет.")
                else:
                    last = df_m.iloc[-1]
                    ta, tb = last["team_a"], last["team_b"]
                    if os.path.exists(RATINGS_FILE):
                        df_r = pd.read_csv(RATINGS_FILE)
                        df_r.loc[df_r["team"].str.upper() == ta.upper(), "rating"] = int(last["old_r_a"])
                        df_r.loc[df_r["team"].str.upper() == tb.upper(), "rating"] = int(last["old_r_b"])
                        df_r.to_csv(RATINGS_FILE, index=False)
                    df_m = df_m.drop(df_m.index[-1])
                    df_m.to_csv(DB_FILE, index=False)
                    st.success(f"Матч {ta} vs {tb} удалён.")
                    st.rerun()

    with tab3:
        st.subheader("🔄 Добавить трансфер")
        df = pd.read_csv(TRANSFERS_FILE)
        c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
        with c1: player = st.text_input("Игрок")
        with c2: from_team = st.text_input("Из команды")
        with c3: to_team = st.text_input("В команду")
        with c4: role = st.selectbox("Роль", ["main", "coach", "bench", "bench2"])
        if st.button("✅ Применить трансфер", use_container_width=True):
            if not player.strip():
                st.error("Укажите имя игрока.")
            else:
                new_row = {"игрок": player, "от": from_team, "куда": to_team, "роль": role}
                df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                df.to_csv(TRANSFERS_FILE, index=False)
                apply_transfer(player, from_team, to_team, role)
                st.toast("Трансфер применён, roster обновлён.")
                st.rerun()

    with tab4:
        st.subheader("🏆 Добавить турнир")
        df_t = pd.read_csv(TOURNAMENTS_FILE)
        c1, c2 = st.columns(2)
        with c1: tournament_name = st.text_input("Название турнира")
        with c2: importance = st.number_input("КФ важности", min_value=0.1, max_value=5.0, value=1.0, step=0.1)
        if st.button("➕ Добавить", use_container_width=True):
            if not tournament_name.strip():
                st.error("Введите название турнира.")
            elif tournament_name in df_t["Название"].values:
                st.error("Такой турнир уже существует.")
            else:
                new_row = {"Название": tournament_name, "Тип": importance, "Статус": "Ближайшие турниры", "Чемпион": "TBD (В процессе)"}
                df_t = pd.concat([df_t, pd.DataFrame([new_row])], ignore_index=True)
                df_t.to_csv(TOURNAMENTS_FILE, index=False)
                st.success("Турнир добавлен.")
                st.rerun()

    with tab5:
        st.subheader("📊 Рейтинг на дату")
        historical_date = st.date_input("Выберите дату", value=load_game_date())
        if st.button("🔍 Сформировать рейтинг", use_container_width=True):
            with st.spinner("Считаем состояние таблиц..."):
                target_dt = datetime.combine(historical_date, datetime.min.time())
                df_hist = get_ratings_on_date(target_dt)
                if df_hist.empty:
                    st.warning("На эту дату матчей ещё не было.")
                else:
                    st.success(f"Рейтинг команд на {historical_date.strftime('%d.%m.%Y')}")
                    df_show = df_hist.copy()
                    df_show.index = range(1, len(df_show) + 1)
                    st.dataframe(df_show, use_container_width=True, height="content")

    with tab6:
        st.subheader("🧠 Симулятор матчей")
        df_r = pd.read_csv(RATINGS_FILE) if os.path.exists(RATINGS_FILE) else pd.DataFrame(columns=["team", "rating"])
        if df_r.empty:
            st.warning("База рейтингов пуста.")
            return
        teams_list = sorted(df_r["team"].unique())
        cur_date_str = load_game_date().strftime("%d.%m.%Y")
        MAPS_POOL = ["Mirage", "Dust2", "Ancient", "Anubis", "Inferno"]
        
        df_h = pd.read_csv(DB_FILE)
        
        def render_recent_form(team_name):
            # Берем 15 последних матчей
            t_hist = df_h[((df_h["team_a"].str.upper() == team_name.upper()) | (df_h["team_b"].str.upper() == team_name.upper()))].sort_index(ascending=False).head(15)
            if t_hist.empty:
                return '<div style="color:#5a6a85;font-size:12px;font-style:italic;margin-top:10px;text-align:center;">Нет недавних матчей</div>'
            
            css = """<style>
            *{box-sizing:border-box}
            .rf-wrap { 
                font-family: Arial, sans-serif; 
                display: flex; 
                flex-direction: column; 
                gap: 6px; 
                max-height: 350px; 
                overflow-y: auto; 
                padding-right: 4px;
            }
            .rf-wrap::-webkit-scrollbar { width: 4px; }
            .rf-wrap::-webkit-scrollbar-track { background: transparent; }
            .rf-wrap::-webkit-scrollbar-thumb { background: #2a3350; border-radius: 2px; }
            .rf-wrap::-webkit-scrollbar-thumb:hover { background: #3a4568; }

            .rf-row { background: #171d2c; border: 1px solid #262f4c; border-radius: 6px; padding: 8px 10px; border-left: 3px solid #262f4c; flex-shrink: 0; }
            .rf-row.win { border-left-color: #28a745; }
            .rf-row.lose { border-left-color: #dc3545; }
            .rf-main { display: flex; justify-content: space-between; align-items: center; }
            .rf-opp { color: #fff; font-size: 11px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 140px; }
            .rf-score { color: #e5e9f0; font-size: 11px; font-weight: 800; background: #0f1420; padding: 2px 6px; border-radius: 4px; border: 1px solid #262f4c; }
            .rf-info { display: flex; justify-content: space-between; margin-top: 4px; align-items: center;}
            .rf-tourn { color: #728299; font-size: 9px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 60%; }
            .rf-maps { display: flex; gap: 4px; flex-wrap: wrap; margin-top: 6px; }
            .rf-tag { font-size: 9px; font-weight: 700; padding: 2px 6px; border-radius: 3px; background: #0f1420; border: 1px solid #262f4c; color: #a0aec0; display: flex; align-items: center; gap: 3px;}
            .rf-tag.w { color: #28a745; border-color: #1a472a; }
            .rf-tag.l { color: #dc3545; border-color: #4a1f26; }
            .rf-pick { background: #e4ae39; color: #000; font-size: 8px; font-weight: 900; padding: 0px 3px; border-radius: 2px; margin-left: 2px; }
            .rf-decider { background: #4a5568; color: #fff; font-size: 8px; font-weight: 900; padding: 0px 3px; border-radius: 2px; margin-left: 2px; }
            </style>"""
            
            html = css + '<div class="rf-wrap">'
            for _, r in t_hist.iterrows():
                is_a = str(r["team_a"]).upper() == team_name.upper()
                opp = str(r["team_b"]) if is_a else str(r["team_a"])
                sa = int(r["score_a"]) if is_a else int(r["score_b"])
                sb = int(r["score_b"]) if is_a else int(r["score_a"])
                won = sa > sb
                row_cls = "rf-row win" if won else "rf-row lose"
                
                t_n = str(r.get("tournament_name", "Турнир"))
                s_n = str(r.get("stage_name", "МАТЧ")).upper()
                
                maps_played = []
                # ВАЖНО: Проверяем ВСЕ 5 карт, а не только первые 3
                for mc, wc in [("map1", "map1_winner"), ("map2", "map2_winner"), ("map3", "map3_winner"), ("map4", "map4_winner"), ("map5", "map5_winner")]:
                    if mc in r and pd.notna(r[mc]) and str(r[mc]) not in ("", "Нет"):
                        m_name = str(r[mc])
                        res = "w" if str(r[wc]).upper() == team_name.upper() else "l"
                        maps_played.append({"name": m_name, "res": res})
                
                m_tags = []
                for i, mp in enumerate(maps_played):
                    pick_by = None
                    is_decider = False
                    
                    # Логика пиков (A, B, A, B) и десайдера (последняя карта)
                    if len(maps_played) == 1: 
                        is_decider = True
                    elif len(maps_played) <= 3:
                        if i == 0: pick_by = "A"
                        elif i == 1: pick_by = "B"
                        elif i == 2: is_decider = True
                    else: # Bo5
                        if i == 0: pick_by = "A"
                        elif i == 1: pick_by = "B"
                        elif i == 2: pick_by = "A"
                        elif i == 3: pick_by = "B"
                        elif i == 4: is_decider = True
                    
                    tag_html = ''
                    if is_decider:
                        tag_html = '<span class="rf-decider">D</span>'
                    elif pick_by == "A" and str(r["team_a"]).upper() == team_name.upper():
                        tag_html = '<span class="rf-pick">P</span>'
                    elif pick_by == "B" and str(r["team_b"]).upper() == team_name.upper():
                        tag_html = '<span class="rf-pick">P</span>'

                    m_tags.append(f'<span class="rf-tag {mp["res"]}">{mp["name"]}{tag_html}</span>')

                maps_html = ""
                if m_tags:
                    maps_html = f'<div class="rf-maps">{"".join(m_tags)}</div>'
                
                html += f'''<div class="{row_cls}">
                    <div class="rf-main">
                        <div class="rf-opp">vs {opp}</div>
                        <div class="rf-score">{sa}:{sb}</div>
                    </div>
                    <div class="rf-info">
                        <div class="rf-tourn">{t_n} · {s_n}</div>
                    </div>
                    {maps_html}
                </div>'''
            html += '</div>'
            return html

        c1, c2 = st.columns(2)
        with c1:
            t_a = st.selectbox("Команда А", teams_list, key="sim_a")
            r_a = get_last_rating(t_a)
            f_a, m_a, w_a, fat_a = get_team_current_form(t_a, cur_date_str, days=90)
            st.metric("Рейтинг", f"{r_a} PTS")
            st.caption(f"Форма: **{round(f_a, 2)}x** ({w_a}W / {m_a}M)")
            
            if fat_a < 1.0:
                st.warning(f"⚠️ Усталость −{round((1.0 - fat_a) * 100)}%")
            else:
                st.write("")
            
            st.components.v1.html(render_recent_form(t_a), height=370)

        with c2:
            t_b = st.selectbox("Команда Б", teams_list, key="sim_b", index=min(1, len(teams_list) - 1))
            r_b = get_last_rating(t_b)
            f_b, m_b, w_b, fat_b = get_team_current_form(t_b, cur_date_str, days=90)
            st.metric("Рейтинг", f"{r_b} PTS")
            st.caption(f"Форма: **{round(f_b, 2)}x** ({w_b}W / {m_b}M)")
            
            if fat_b < 1.0:
                st.warning(f"⚠️ Усталость −{round((1.0 - fat_b) * 100)}%")
            else:
                st.write("")
            
            st.components.v1.html(render_recent_form(t_b), height=370)

        # --- ДАЛЬШЕ ИДЕТ СТАРАЯ ЛОГИКА СИМУЛЯЦИИ ---
        df_h["_dt"] = pd.to_datetime(df_h["date"], format="%d.%m.%Y", errors="coerce")
        df_r_map = dict(zip(df_r["team"].str.upper(), df_r["rating"]))
        cur_date = load_game_date()

        def map_stats(team, map_name, opp=None, days=None, weighted=True):
            t_up = team.upper()
            m_up = map_name.upper()
            o_up = opp.upper() if opp else None
            games_w, wins_w = 0.0, 0.0
            
            for _, r in df_h.iterrows():
                if days is not None and (pd.isna(r["_dt"]) or (cur_date - r["_dt"]).days > days):
                    continue
                ta, tb = str(r["team_a"]).upper(), str(r["team_b"]).upper()
                is_a = ta == t_up
                is_b = tb == t_up
                if not (is_a or is_b): continue
                
                other = tb if is_a else ta
                if o_up and other != o_up: continue
                
                for mc, wc in [("map1", "map1_winner"), ("map2", "map2_winner"), ("map3", "map3_winner")]:
                    if mc in r and str(r[mc]).upper() == m_up:
                        won = str(r[wc]).upper() == t_up
                        w = 1.0
                        if weighted:
                            days_ago = (cur_date - r["_dt"]).days if pd.notna(r["_dt"]) else 180
                            w_time = max(0.1, 1.0 - (days_ago / 180) * 0.9)
                            opp_r = df_r_map.get(other, 300)
                            w_opp = max(0.3, min(2.0, opp_r / 300))
                            w = w_time * w_opp
                        games_w += w
                        if won: wins_w += w
            return games_w, wins_w

        def wr_calc(team, mp, opp=None, days=None):
            gw, ww = map_stats(team, mp, opp, days, weighted=True)
            return (ww + 2) / (gw + 4) * 100, gw

        def wr_final(team, mp, opp):
            wr_hist, g_hist = wr_calc(team, mp, days=180)
            wr_fresh, g_fresh = wr_calc(team, mp, days=14)
            w_fresh = 0.0
            if g_fresh > 0.1: w_fresh = min(0.5, g_fresh / 10)
            wr = wr_hist * (1 - w_fresh) + wr_fresh * w_fresh
            
            if opp:
                wr_h2h, g_h2h = wr_calc(team, mp, opp)
                w_h2h = 0.0
                if g_h2h >= 0.5: w_h2h = 0.3 if g_h2h < 4 else 0.6
                wr = wr * (1 - w_h2h) + wr_h2h * w_h2h
            return wr, wr_hist, wr_fresh, g_fresh, wr_h2h, g_h2h

        base_a = (r_a + int((f_a - 1.0) * 100)) * fat_a
        base_b = (r_b + int((f_b - 1.0) * 100)) * fat_b

        picked = st.multiselect("Карты для серии (1 для Bo1, 3 для Bo3, 5 для Bo5)", MAPS_POOL)

        if not picked:
            st.info("Выберите хотя бы одну карту.")
            return

        def calc_p_map(mp, tired=True):
            wr_a_m, *_ = wr_final(t_a, mp, t_b)
            wr_b_m, *_ = wr_final(t_b, mp, t_a)
            mult_a = wr_a_m / 50
            mult_b = wr_b_m / 50
            fa = fat_a if tired else 1.0
            fb = fat_b if tired else 1.0
            ba = (r_a + int((f_a - 1.0) * 100)) * fa
            bb = (r_b + int((f_b - 1.0) * 100)) * fb
            ea = ba * mult_a
            eb = bb * mult_b
            p = (1 / (1 + 10 ** ((eb - ea) / 400))) * 100
            return round(max(5, min(95, p)), 1)

        map_probs = []
        for mp in picked:
            map_probs.append((mp, calc_p_map(mp, tired=True)))

        st.write("---")
        st.write("### 📊 Шансы на выбранных картах")
        rows_html = '<div style="font-family:Arial;background:#171d2c;border:1px solid #262f4c;border-radius:10px;padding:14px;">'
        for mp, p_a in map_probs:
            p_b = round(100 - p_a, 1)
            c_a = "#28a745" if p_a > p_b else ("#dc3545" if p_b > p_a else "#a0aec0")
            c_b = "#28a745" if p_b > p_a else ("#dc3545" if p_a > p_b else "#a0aec0")
            
            note_html = ""
            if fat_a < 1.0 or fat_b < 1.0:
                p_a_fresh = calc_p_map(mp, tired=False)
                p_b_fresh = round(100 - p_a_fresh, 1)
                note_html = f'<div style="color:#3d4a63;font-size:10px;margin-top:4px;font-style:italic;text-align:center;">без усталости: {p_a_fresh}% — {p_b_fresh}%</div>'
            
            rows_html += f'''<div style="padding:12px 0;border-bottom:1px solid #222b3e;">
              <div style="display:grid;grid-template-columns:1fr 100px 1fr;gap:10px;align-items:center;">
                <div style="color:{c_a};font-weight:800;text-align:right;font-size:15px;">{p_a}%</div>
                <div style="color:#a0aec0;font-weight:800;text-align:center;font-size:11px;text-transform:uppercase;letter-spacing:.5px;">{mp}</div>
                <div style="color:{c_b};font-weight:800;font-size:15px;">{p_b}%</div>
              </div>
              {note_html}
            </div>'''
        rows_html += '</div>'
        st.components.v1.html(rows_html, height=len(map_probs) * 60 + 60)

        st.write("---")
        st.write("### 🎲 Симуляция серии")
        sim_c1, sim_c2, sim_c3 = st.columns(3)
        import random

        def run_series(needed, maps_to_play):
            m_a, m_b = 0, 0
            hist = []
            for mp, p_a in maps_to_play:
                if m_a >= needed or m_b >= needed: break
                if random.random() * 100 < p_a:
                    m_a += 1
                    hist.append(f"{mp}: <b style='color:#28a745;'>{t_a}</b>")
                else:
                    m_b += 1
                    hist.append(f"{mp}: <b style='color:#dc3545;'>{t_b}</b>")
            return m_a, m_b, hist

        def show_result(needed, maps_to_play):
            if len(maps_to_play) < needed * 2 - 1:
                st.error(f"Нужно минимум {needed * 2 - 1} карт")
                return
            m_a, m_b, hist = run_series(needed, maps_to_play)
            s_co = "#28a745" if m_a > m_b else "#dc3545"
            hist_html = "<br>".join(hist)
            st.components.v1.html(f'''<div style="background:#171d2c;border:1px solid #262f4c;border-radius:8px;padding:16px;margin-top:10px;font-family:Arial;text-align:center;">
              <div style="color:#a0aec0;font-size:12px;margin-bottom:10px;">Счёт серии</div>
              <div><span style="color:{s_co};font-size:32px;font-weight:900;">{m_a}:{m_b}</span></div>
              <div style="color:#a0aec0;font-size:12px;margin-top:14px;line-height:1.8;">{hist_html}</div>
            </div>''', height=140 + len(hist) * 20)

        with sim_c1:
            if st.button("Bo1", use_container_width=True):
                show_result(1, map_probs[:1])
        with sim_c2:
            if st.button("Bo3", use_container_width=True):
                show_result(2, map_probs[:3])
        with sim_c3:
            if st.button("Bo5", use_container_width=True):
                show_result(3, map_probs[:5])