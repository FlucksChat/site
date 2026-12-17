import streamlit as st
import pandas as pd

CALENDAR_FILE, ROSTER_FILE, TRANSFERS_FILE, DB_FILE, RATINGS_FILE, TOURNAMENTS_FILE = "csv/calendar.csv", "csv/roster.csv", "csv/transfers.csv", "csv/matches.csv", "csv/ratings.csv", "csv/tournaments.csv"


def trans():
    st.header("🔄 Трансферы")
    tab1, tab2, tab3 = st.tabs(["🔄 Последние трансферы", "👤 Свободные агенты", "🪑 Игроки на замене"])

    css = """<style>
    *{box-sizing:border-box}
    .tr-scroll{max-height:520px;overflow-y:auto;padding-right:6px;font-family:Arial,sans-serif}
    .tr-scroll::-webkit-scrollbar{width:6px}
    .tr-scroll::-webkit-scrollbar-thumb{background:#2a3350;border-radius:3px}
    .tr-list{display:flex;flex-direction:column;gap:6px}
    .tr-card{display:grid;grid-template-columns:180px 1fr 80px;gap:12px;align-items:center;background:#171d2c;border:1px solid #262f4c;border-radius:8px;padding:10px 14px;border-left:3px solid #262f4c}
    .tr-card.main{border-left-color:#28a745}
    .tr-card.coach{border-left-color:#1f6feb}
    .tr-card.bench{border-left-color:#6b4f2a}
    .tr-card.fa{border-left-color:#a0aec0}
    .tr-player{color:#fff;font-weight:700;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .tr-route{display:flex;align-items:center;justify-content:center;gap:10px;font-size:12px;font-weight:700;min-width:0}
    .tr-old{color:#9aa5b5;text-transform:uppercase;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .tr-arrow{color:#35d46a;font-size:16px;line-height:1}
    .tr-new{color:#fff;text-transform:uppercase;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .tr-badge{background:#0f1420;border:1px solid #2a3350;color:#a0aec0;border-radius:5px;padding:3px 10px;font-size:10px;font-weight:800;letter-spacing:.4px;text-align:center;text-transform:uppercase}
    .tr-badge.main{background:#1a472a;color:#4ade80;border-color:#1a472a}
    .tr-badge.coach{background:#1f6feb;color:#fff;border-color:#1f6feb}
    .tr-badge.bench{background:#3a2a15;color:#f0a55a;border-color:#3a2a15}
    .tr-badge.fa{background:#252f46;color:#a0aec0;border-color:#252f46}
    .tr-empty{color:#5a6a85;font-size:13px;font-style:italic;text-align:center;padding:30px 10px;background:#171d2c;border:1px dashed #2a3350;border-radius:8px}
    @media (max-width:640px){
      .tr-card{grid-template-columns:1fr auto;grid-template-areas:"p b" "r r";gap:6px 8px;padding:10px 12px}
      .tr-card .tr-player{grid-area:p;font-size:12px}
      .tr-card .tr-badge{grid-area:b}
      .tr-card .tr-route{grid-area:r;justify-content:flex-start;font-size:11px}
    }
    </style>"""

    def badge_cls(role):
        r = str(role).lower()
        if r in ("main", "starter"): return "main"
        if r == "coach": return "coach"
        if r.startswith("bench"): return "bench"
        if r == "free_agent": return "fa"
        return ""

    with tab1:
        st.subheader("Последние трансферы")
        df = pd.read_csv(TRANSFERS_FILE)
        if df.empty:
            st.markdown(css + '<div class="tr-empty">Трансферов пока нет.</div>', unsafe_allow_html=True)
        else:
            df = df.iloc[::-1].reset_index(drop=True)
            html = css + '<div class="tr-scroll"><div class="tr-list">'
            for _, row in df.iterrows():
                role = str(row.get("роль", "")).lower()
                cls = badge_cls(role)
                html += f'''<div class="tr-card {cls}">
                  <div class="tr-player">{row["игрок"]}</div>
                  <div class="tr-route"><span class="tr-old">{row["от"]}</span><span class="tr-arrow">→</span><span class="tr-new">{row["куда"]}</span></div>
                  <div class="tr-badge {cls}">{role.upper()}</div>
                </div>'''
            html += '</div></div>'
            needed = len(df) * 56 + 30
            st.components.v1.html(html, height=min(needed, 560), scrolling=False)

    with tab2:
        st.subheader("Свободные агенты")
        roster = pd.read_csv(ROSTER_FILE)
        free_agents = roster[roster["status"].str.lower() == "free_agent"]
        if free_agents.empty:
            st.markdown(css + '<div class="tr-empty">Свободных агентов нет.</div>', unsafe_allow_html=True)
        else:
            html = css + '<div class="tr-scroll"><div class="tr-list">'
            for _, row in free_agents.iterrows():
                html += f'''<div class="tr-card fa">
                  <div class="tr-player">{row["player"]}</div>
                  <div class="tr-route"><span class="tr-new">Свободный агент</span></div>
                  <div class="tr-badge fa">FA</div>
                </div>'''
            html += '</div></div>'
            needed = len(free_agents) * 56 + 30
            st.components.v1.html(html, height=min(needed, 560), scrolling=False)

    with tab3:
        st.subheader("Игроки на замене")
        roster = pd.read_csv(ROSTER_FILE)
        bench = roster[roster["status"].str.lower().str.startswith("bench", na=False)]
        if bench.empty:
            st.markdown(css + '<div class="tr-empty">Игроков на замене нет.</div>', unsafe_allow_html=True)
        else:
            html = css + '<div class="tr-scroll"><div class="tr-list">'
            for _, row in bench.iterrows():
                label = str(row["status"]).upper()
                html += f'''<div class="tr-card bench">
                  <div class="tr-player">{row["player"]}</div>
                  <div class="tr-route"><span class="tr-old">{row["team"]}</span></div>
                  <div class="tr-badge bench">{label}</div>
                </div>'''
            html += '</div></div>'
            needed = len(bench) * 56 + 30
            st.components.v1.html(html, height=min(needed, 560), scrolling=False)