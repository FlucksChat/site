import streamlit as st
import pandas as pd

CALENDAR_FILE, ROSTER_FILE, TRANSFERS_FILE, DB_FILE, RATINGS_FILE, TOURNAMENTS_FILE = "csv/calendar.csv", "csv/roster.csv", "csv/transfers.csv", "csv/matches.csv", "csv/ratings.csv", "csv/tournaments.csv"
from modules.backend import calculate_vrs_real, get_last_rating, load_game_date, update_team_rating


def vvod():
    st.header("📝 Добавить новый матч")

    input_css = """<style>
    *{box-sizing:border-box}
    .vv-label{color:#a0aec0;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;margin-bottom:6px}
    .vv-score{background:linear-gradient(145deg,#1a2138 0%,#131829 100%);border:1px solid #2a3350;border-radius:12px;padding:16px 22px;text-align:center;font-family:Arial,sans-serif;margin:10px 0 18px 0}
    .vv-score-lbl{color:#728299;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px}
    .vv-score-val{display:inline-flex;align-items:center;gap:14px;background:#0f1420;border:1px solid #2a3350;border-radius:10px;padding:6px 26px}
    .vv-s-a,.vv-s-b{font-size:42px;font-weight:900;letter-spacing:1px;line-height:1}
    .vv-s-sep{color:#5a6a85;font-size:32px;font-weight:800;line-height:1}
    .vv-map{background:#171d2c;border:1px solid #262f4c;border-radius:8px;padding:12px;margin-bottom:8px}
    .vv-map-head{color:#728299;font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;margin-bottom:6px}
    @media (max-width:640px){
      .vv-score{padding:12px 14px}
      .vv-s-a,.vv-s-b{font-size:34px}
      .vv-score-val{gap:10px;padding:5px 18px}
    }
    </style>"""
    st.markdown(input_css, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    team_a = c1.text_input("Команда А").strip().upper()
    team_b = c2.text_input("Команда Б").strip().upper()

    maps_options = ["Mirage", "Dust2", "Ancient", "Anubis", "Inferno"]
    t_opts = [team_a if team_a else "Команда А", team_b if team_b else "Команда Б"]

    if "match_maps" not in st.session_state:
        st.session_state.match_maps = [{"map": "Mirage", "winner": t_opts[0]}]

    for idx, m_data in enumerate(st.session_state.match_maps):
        st.markdown(f'<div class="vv-map-head">Карта {idx + 1}</div>', unsafe_allow_html=True)
        cm1, cm2 = st.columns([1, 2])
        cur_map = m_data["map"] if m_data["map"] in maps_options else maps_options[0]
        m_data["map"] = cm1.selectbox(
            f"Карта {idx + 1}", maps_options,
            key=f"sel_map_{idx}",
            index=maps_options.index(cur_map),
            label_visibility="collapsed"
        )
        cur_winner = m_data.get("winner", t_opts[0])
        if cur_winner not in t_opts:
            cur_winner = t_opts[0]
        m_data["winner"] = cm2.radio(
            f"Победитель {idx + 1}", t_opts,
            key=f"rad_win_{idx}",
            index=t_opts.index(cur_winner),
            horizontal=True,
            label_visibility="collapsed"
        )

    bc1, bc2 = st.columns(2)
    with bc1:
        if len(st.session_state.match_maps) < 5:
            if st.button("➕ Добавить карту", use_container_width=True):
                st.session_state.match_maps.append({"map": "Mirage", "winner": t_opts[0]})
                st.rerun()
    with bc2:
        if len(st.session_state.match_maps) > 1:
            if st.button("❌ Удалить карту", use_container_width=True):
                st.session_state.match_maps.pop()
                st.rerun()

    score_a, score_b = 0, 0
    for m_data in st.session_state.match_maps:
        if m_data["winner"] == team_a:
            score_a += 1
        else:
            score_b += 1

    if score_a > score_b:
        color_a, color_b = "#28a745", "#dc3545"
    elif score_b > score_a:
        color_a, color_b = "#dc3545", "#28a745"
    else:
        color_a, color_b = "#94a3b8", "#94a3b8"

    st.markdown(f'''<div class="vv-score">
      <div class="vv-score-lbl">Итоговый счёт серии</div>
      <div class="vv-score-val">
        <span class="vv-s-a" style="color:{color_a};">{score_a}</span>
        <span class="vv-s-sep">:</span>
        <span class="vv-s-b" style="color:{color_b};">{score_b}</span>
      </div>
    </div>''', unsafe_allow_html=True)

    df_t = pd.read_csv(TOURNAMENTS_FILE)
    all_active_t = []
    if not df_t.empty and "Статус" in df_t.columns:
        active = df_t[df_t["Статус"] == "Ближайшие турниры"]
        all_active_t = active["Название"].values.tolist() if not active.empty else []

    r3c1, r3c2 = st.columns(2)
    selected_t_name = r3c1.selectbox("Турнир:", options=all_active_t if all_active_t else ["Нет активных турниров"])
    stage_type = r3c2.selectbox("Этап:", options=["1 stage", "2 stage", "3 stage", "quarter-final", "semi-final", "3rd-place", "final"])

    if st.button("💾 Сохранить матч", use_container_width=True):
        if selected_t_name == "Нет активных турниров":
            st.error("Создайте активный турнир!")
        elif not team_a or not team_b or team_a == team_b:
            st.error("Ошибка в названиях команд!")
        elif score_a == score_b:
            st.error("В системе Valve VRS не может быть ничьей по картам!")
        else:
            p = 1 if score_a > score_b else 0
            base_k = 1.0
            if not df_t.empty and selected_t_name in df_t["Название"].values:
                base_k = float(df_t[df_t["Название"] == selected_t_name].iloc[0]["Тип"])
            stage_mod = {"1 stage": 0.8, "2 stage": 1.0, "3 stage": 1.1, "quarter-final": 1.2, "semi-final": 1.2, "3rd-place": 1.2, "final": 1.5}[stage_type]
            calculated_k = round(base_k * stage_mod, 2)
            old_ra, old_rb = get_last_rating(team_a), get_last_rating(team_b)
            change_a, change_b = calculate_vrs_real(old_ra, old_rb, calculated_k, p, stage_type, score_a=score_a, score_b=score_b)
            new_ra, new_rb = max(0, old_ra + change_a), max(0, old_rb + change_b)
            update_team_rating(team_a, new_ra)
            update_team_rating(team_b, new_rb)

            m_maps = st.session_state.get("match_maps", [])
            maps_data = {}
            for i in range(5):
                maps_data[f"map{i+1}"] = m_maps[i]["map"] if len(m_maps) > i else "Нет"
                maps_data[f"map{i+1}_winner"] = m_maps[i]["winner"] if len(m_maps) > i else "Нет"

            new_row = {
                "date": load_game_date().strftime("%d.%m.%Y"),
                "tournament_name": selected_t_name,
                "stage_name": stage_type,
                "team_a": team_a, "team_b": team_b,
                "score_a": int(score_a), "score_b": int(score_b),
                "k": calculated_k, "p": int(p),
                "change_a": int(change_a), "change_b": int(change_b),
                "old_r_a": int(old_ra), "old_r_b": int(old_rb),
                **maps_data
            }
            pd.concat([pd.read_csv(DB_FILE), pd.DataFrame([new_row])], ignore_index=True).to_csv(DB_FILE, index=False)
            st.success("Матч успешно сохранён!")
            st.session_state.match_maps = [{"map": "Mirage", "winner": t_opts[0]}]
            rc1, rc2 = st.columns(2)
            rc1.metric(team_a, f"{new_ra} PTS", change_a)
            rc2.metric(team_b, f"{new_rb} PTS", change_b)