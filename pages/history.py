import streamlit as st
import pandas as pd

CALENDAR_FILE, ROSTER_FILE, TRANSFERS_FILE, DB_FILE, RATINGS_FILE, TOURNAMENTS_FILE = "csv/calendar.csv", "csv/roster.csv", "csv/transfers.csv", "csv/matches.csv", "csv/ratings.csv", "csv/tournaments.csv"


def history():
    st.header("📜 История матчей")
    df_h = pd.read_csv(DB_FILE)
    if df_h.empty:
        st.info("Матчей пока нет.")
        return

    df_h = df_h.sort_index(ascending=False).reset_index(drop=True)

    css = """<style>
    *{box-sizing:border-box}
    .hist-wrap{font-family:Arial,sans-serif;display:flex;flex-direction:column;gap:8px}
    .hist-head{display:grid;grid-template-columns:80px 1fr 1fr 60px 90px;gap:10px;padding:10px 14px;background:#0f1420;color:#728299;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;border-radius:8px;border:1px solid #262f4c}
    .hist-row{display:grid;grid-template-columns:80px 1fr 1fr 60px 90px;gap:10px;padding:12px 14px;background:#171d2c;border:1px solid #262f4c;border-radius:8px;align-items:center;border-left:3px solid #262f4c;transition:border-color .15s,background .15s}
    .hist-row:hover{background:#1d2540}
    .hist-row.win{border-left-color:#28a745}
    .hist-row.lose{border-left-color:#dc3545}
    .hist-date{color:#a0aec0;font-size:12px;font-weight:600}
    .hist-tourn{color:#728299;font-size:11px;grid-column:1/-1;margin:-4px 0 0 0;letter-spacing:.3px}
    .hist-team{color:#fff;font-weight:700;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .hist-team.lost{color:#728299;font-weight:600}
    .hist-score{color:#a0aec0;font-size:13px;font-weight:700;text-align:center;background:#0f1420;padding:4px 0;border-radius:5px;border:1px solid #262f4c}
    .hist-vrs{font-size:12px;font-weight:700;text-align:right}
    .hist-vrs.pos{color:#28a745}
    .hist-vrs.neg{color:#dc3545}
    .hist-vrs.zero{color:#728299}
    .hist-vrs span{display:block;font-size:10px;color:#5a6a85;font-weight:600}
    @media (max-width:640px){
      .hist-head{display:none}
      .hist-row{grid-template-columns:1fr auto 1fr;grid-template-areas:"a s b" "t t t" "d v v";gap:6px 8px;padding:10px 12px}
      .hist-row .hist-team-a{grid-area:a;text-align:left}
      .hist-row .hist-team-b{grid-area:b;text-align:right}
      .hist-row .hist-score{grid-area:s;min-width:44px}
      .hist-row .hist-date{grid-area:d;font-size:11px}
      .hist-row .hist-tourn{grid-area:t;font-size:10px}
      .hist-row .hist-vrs{grid-area:v}
    }
    </style>"""

    html = css + '<div class="hist-wrap"><div class="hist-head"><div>Дата</div><div>Команда А</div><div>Команда Б</div><div style="text-align:center">Счёт</div><div style="text-align:right">VRS (А/Б)</div></div>'

    for _, r in df_h.iterrows():
        m_date = str(r.get("date", "-"))
        t_name = str(r.get("tournament_name", "Без турнира"))
        s_name = str(r.get("stage_name", "МАТЧ")).upper()
        ta, tb = r["team_a"], r["team_b"]
        sa, sb = int(r["score_a"]), int(r["score_b"])
        ca, cb = int(r["change_a"]), int(r["change_b"])
        p = int(r["p"])
        a_cls = "hist-team" if p == 1 else "hist-team lost"
        b_cls = "hist-team" if p == 0 else "hist-team lost"
        a_vrs_cls = "hist-vrs pos" if ca > 0 else ("hist-vrs neg" if ca < 0 else "hist-vrs zero")
        b_vrs_cls = "hist-vrs pos" if cb > 0 else ("hist-vrs neg" if cb < 0 else "hist-vrs zero")
        a_sign = f"+{ca}" if ca > 0 else str(ca)
        b_sign = f"+{cb}" if cb > 0 else str(cb)
        html += f'''<div class="hist-row">
          <div class="hist-date">{m_date}</div>
          <div class="{a_cls} hist-team-a">{ta}</div>
          <div class="{b_cls} hist-team-b">{tb}</div>
          <div class="hist-score">{sa}:{sb}</div>
          <div class="{a_vrs_cls}">{a_sign}<span>{b_sign}</span></div>
          <div class="hist-tourn">{t_name} / {s_name}</div>
        </div>'''

    html += '</div>'
    st.components.v1.html(html, height=len(df_h) * 88 + 120, scrolling=True)