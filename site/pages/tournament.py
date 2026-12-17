import streamlit as st
import pandas as pd

CALENDAR_FILE, ROSTER_FILE, TRANSFERS_FILE, DB_FILE, RATINGS_FILE, TOURNAMENTS_FILE = "csv/calendar.csv", "csv/roster.csv", "csv/transfers.csv", "csv/matches.csv", "csv/ratings.csv", "csv/tournaments.csv"


def tour():
    st.header("🏆 Календарь и история турниров")
    df_tournaments = pd.read_csv(TOURNAMENTS_FILE)

    t_tab1, t_tab2 = st.tabs(["📅 Ближайшие турниры", "🥇 Прошедшие турниры"])

    card_css = """<style>
    *{box-sizing:border-box}
    .tour-list{display:flex;flex-direction:column;gap:8px;font-family:Arial,sans-serif}
    .tour-card{background:#171d2c;border:1px solid #262f4c;border-radius:10px;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:14px;border-left:3px solid #262f4c}
    .tour-card:hover{background:#1d2540}
    .tour-card.active{border-left-color:#3b82f6}
    .tour-card.past{border-left-color:#e4ae39}
    .tour-name{color:#fff;font-weight:700;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .tour-type{color:#728299;font-size:11px;font-weight:600;margin-top:3px;text-transform:uppercase;letter-spacing:.4px}
    .tour-champ{color:#e4ae39;font-weight:800;font-size:13px;text-align:right;white-space:nowrap}
    .tour-badge{background:#0f1420;border:1px solid #2a3350;border-radius:5px;padding:3px 10px;color:#a0aec0;font-weight:700;font-size:11px;margin-left:10px;display:inline-block}
    .tour-scroll{max-height:420px;overflow-y:auto;padding-right:6px}
    .tour-scroll::-webkit-scrollbar{width:6px}
    .tour-scroll::-webkit-scrollbar-thumb{background:#2a3350;border-radius:3px}
    @media (max-width:640px){
      .tour-card{flex-direction:column;align-items:flex-start;gap:6px;padding:12px}
      .tour-champ{text-align:left}
      .tour-scroll{max-height:360px}
    }
    </style>"""

    with t_tab1:
        st.subheader("Текущие и будущие чемпионаты")
        f_active = df_tournaments[df_tournaments["Статус"] == "Ближайшие турниры"].iloc[::-1].reset_index(drop=True)
        if f_active.empty:
            st.info("Активных турниров нет.")
        else:
            html = card_css + '<div class="tour-scroll"><div class="tour-list">'
            for _, r in f_active.iterrows():
                html += f'''<div class="tour-card active">
                  <div><div class="tour-name">{r["Название"]}</div><div class="tour-type">КФ {r["Тип"]}</div></div>
                  <div><span class="tour-badge">В ПРОЦЕССЕ</span></div>
                </div>'''
            html += '</div></div>'
            needed_h = len(f_active) * 76 + 40
            st.components.v1.html(html, height=min(needed_h, 460), scrolling=False)

        st.write("---")
        st.markdown("**🏁 Завершить турнир и вписать чемпиона:**")
        with st.form("complete_tournament_form"):
            t_to_finish = st.selectbox("Турнир", options=f_active["Название"].values if not f_active.empty else ["Нет доступных"])
            winner_team = st.text_input("Название чемпиона").strip().upper()
            if st.form_submit_button("Завершить"):
                if t_to_finish != "Нет доступных" and winner_team:
                    df_tournaments.loc[df_tournaments["Название"] == t_to_finish, ["Статус", "Чемпион"]] = ["Прошедшие турниры", winner_team]
                    df_tournaments.to_csv(TOURNAMENTS_FILE, index=False)
                    st.rerun()
                else:
                    st.error("Укажите корректные данные!")

    with t_tab2:
        st.subheader("История завершенных чемпионатов")
        f_past = df_tournaments[df_tournaments["Статус"] == "Прошедшие турниры"].iloc[::-1].reset_index(drop=True)
        if f_past.empty:
            st.info("Завершенных турниров пока нет.")
        else:
            html = card_css + '<div class="tour-scroll"><div class="tour-list">'
            for _, r in f_past.iterrows():
                html += f'''<div class="tour-card past">
                  <div><div class="tour-name">{r["Название"]}</div><div class="tour-type">КФ {r["Тип"]}</div></div>
                  <div class="tour-champ">🏆 {r["Чемпион"]}</div>
                </div>'''
            html += '</div></div>'
            needed_h = len(f_past) * 76 + 40
            st.components.v1.html(html, height=min(needed_h, 460), scrolling=False)

            st.write("---")
            sel_t = st.selectbox("Турнир для просмотра сетки", options=f_past["Название"].values)
            df_m = pd.read_csv(DB_FILE)
            t_m = df_m[df_m["tournament_name"] == sel_t]
            if t_m.empty:
                st.info("Матчей нет.")
            else:
                sub1, sub2, sub3 = st.tabs(["📦 1 Stage", "🗂️ 2 Stage", "🔥 Сетка HLTV"])

                match_css = """<style>
                *{box-sizing:border-box}
                .sm-scroll{max-height:500px;overflow-y:auto;padding-right:6px;font-family:Arial,sans-serif}
                .sm-scroll::-webkit-scrollbar{width:6px}
                .sm-scroll::-webkit-scrollbar-thumb{background:#2a3350;border-radius:3px}
                .sm-list{display:flex;flex-direction:column;gap:6px}
                .sm-row{display:grid;grid-template-columns:1fr 54px 1fr;gap:10px;padding:10px 14px;background:#171d2c;border:1px solid #262f4c;border-radius:8px;align-items:center;border-left:3px solid #262f4c}
                .sm-row.a-win{border-left-color:#28a745}
                .sm-row.b-win{border-left-color:#dc3545}
                .sm-team{font-weight:700;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
                .sm-team.win{color:#fff}
                .sm-team.lose{color:#728299;font-weight:600}
                .sm-score{color:#e5e9f0;font-size:12px;font-weight:800;text-align:center;background:#0f1420;padding:3px 0;border-radius:4px;border:1px solid #262f4c}
                </style>"""

                def render_list(df_stage):
                    if df_stage.empty:
                        st.caption("Матчей на этой стадии нет.")
                        return
                    h = match_css + '<div class="sm-scroll"><div class="sm-list">'
                    for _, r in df_stage.iterrows():
                        a_win = int(r["p"]) == 1
                        row_cls = "sm-row a-win" if a_win else "sm-row b-win"
                        a_cls = "sm-team win" if a_win else "sm-team lose"
                        b_cls = "sm-team lose" if a_win else "sm-team win"
                        h += f'''<div class="{row_cls}">
                          <div class="{a_cls}" style="text-align:left;">{r["team_a"]}</div>
                          <div class="sm-score">{int(r["score_a"])}:{int(r["score_b"])}</div>
                          <div class="{b_cls}" style="text-align:right;">{r["team_b"]}</div>
                        </div>'''
                    h += '</div></div>'
                    needed = len(df_stage) * 46 + 40
                    st.components.v1.html(h, height=min(needed, 540), scrolling=False)

                with sub1: render_list(t_m[t_m["stage_name"] == "1 stage"])
                with sub2: render_list(t_m[t_m["stage_name"] == "2 stage"])

                with sub3:
                    m_q = t_m[t_m["stage_name"] == "quarter-final"].reset_index(drop=True)
                    m_s = t_m[t_m["stage_name"] == "semi-final"].reset_index(drop=True)
                    m_f = t_m[t_m["stage_name"] == "final"].reset_index(drop=True)
                    m_3 = t_m[t_m["stage_name"] == "3rd-place"].reset_index(drop=True)

                    def match_html(r):
                        a_win = int(r["p"]) == 1
                        aw = "team win" if a_win else "team lose"
                        bw = "team lose" if a_win else "team win"
                        return f'''<div class="match">
                          <div class="{aw}"><span>{r["team_a"]}</span><span class="score">{int(r["score_a"])}</span></div>
                          <div class="{bw}"><span>{r["team_b"]}</span><span class="score">{int(r["score_b"])}</span></div>
                        </div>'''

                    bracket_css = """<style>
                    *{box-sizing:border-box}
                    .bracket-wrap{background:#171d2c;border:1px solid #262f4c;border-radius:12px;padding:24px;font-family:Arial,sans-serif;overflow-x:auto}
                    .bracket{display:flex;gap:60px;align-items:flex-start;min-width:max-content}
                    .col{display:flex;flex-direction:column;width:220px}
                    .col-header{color:#728299;font-weight:800;font-size:11px;text-transform:uppercase;letter-spacing:.7px;text-align:center;margin-bottom:14px;padding-bottom:8px;border-bottom:1px solid #262f4c}
                    .match{background:#0f1420;border:1px solid #2a3350;border-radius:6px;padding:2px 0;margin-bottom:10px;position:relative}
                    .team{display:flex;justify-content:space-between;align-items:center;padding:8px 12px;font-size:12px;font-weight:700;height:34px;border-left:3px solid transparent}
                    .team.win{color:#fff;border-left-color:#28a745;background:linear-gradient(90deg,rgba(40,167,69,.08),transparent)}
                    .team.lose{color:#5a6a85}
                    .team span:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:150px}
                    .score{font-weight:900;font-size:13px;color:#e5e9f0}
                    .col-q .match::after{content:"";position:absolute;right:-30px;top:50%;width:30px;height:2px;background:#2a3350;transform:translateY(-50%)}
                    .col-s .match::before{content:"";position:absolute;left:-30px;top:50%;width:30px;height:2px;background:#2a3350;transform:translateY(-50%)}
                    .col-s .match::after{content:"";position:absolute;right:-30px;top:50%;width:30px;height:2px;background:#2a3350;transform:translateY(-50%)}
                    .col-f .match::before{content:"";position:absolute;left:-30px;top:50%;width:30px;height:2px;background:#2a3350;transform:translateY(-50%)}
                    .col-f .match{box-shadow:0 0 0 1px rgba(228,174,57,.3), 0 6px 20px rgba(228,174,57,.1)}
                    .col-f .team.win{border-left-color:#e4ae39;background:linear-gradient(90deg,rgba(228,174,57,.1),transparent)}
                    .col-s{margin-top:80px}
                    .col-f{margin-top:170px}
                    .third-header{color:#cd7f32 !important;border-bottom-color:#cd7f32 !important}
                    .third-box .team.win{border-left-color:#cd7f32;background:linear-gradient(90deg,rgba(205,127,50,.1),transparent)}
                    .empty{color:#5a6a85;font-size:12px;font-style:italic;text-align:center;padding:20px;background:#0f1420;border:1px dashed #2a3350;border-radius:6px}
                    @media (max-width:900px){
                      .bracket{gap:30px}
                      .col{width:180px}
                      .col-q .match::after,.col-s .match::before,.col-s .match::after,.col-f .match::before{display:none}
                    }
                    </style>"""

                    q_html = "".join(match_html(r) for _, r in m_q.iterrows()) or '<div class="empty">Нет игр</div>'
                    s_html = "".join(match_html(r) for _, r in m_s.iterrows()) or '<div class="empty">Нет игр</div>'
                    f_html = "".join(match_html(r) for _, r in m_f.iterrows()) or '<div class="empty">Нет финала</div>'
                    t3_html = "".join(match_html(r) for _, r in m_3.iterrows()) or '<div class="empty">Нет матча</div>'

                    bracket_html = bracket_css + f'''<div class="bracket-wrap"><div class="bracket">
                      <div class="col col-q">
                        <div class="col-header">Quarter-finals</div>
                        {q_html}
                        <div class="col-header third-header" style="margin-top:24px;">🥉 3rd place</div>
                        <div class="third-box">{t3_html}</div>
                      </div>
                      <div class="col col-s">
                        <div class="col-header">Semi-finals</div>
                        {s_html}
                      </div>
                      <div class="col col-f">
                        <div class="col-header">🏆 Grand final</div>
                        {f_html}
                      </div>
                    </div></div>'''

                    st.components.v1.html(bracket_html, height=620, scrolling=True)

    st.write("---")
    with st.form("delete_tournament_form"):
        t_to_delete = st.selectbox("Турнир для полного удаления", options=[str(n) for n in df_tournaments["Название"].values] if not df_tournaments.empty else ["Нет турниров"])
        if st.form_submit_button("❌ Удалить турнир"):
            if t_to_delete != "Нет турниров":
                df_tournaments = df_tournaments[df_tournaments["Название"] != t_to_delete]
                df_tournaments.to_csv(TOURNAMENTS_FILE, index=False)
                st.rerun()