import streamlit as st
import pandas as pd

CALENDAR_FILE, ROSTER_FILE, TRANSFERS_FILE, DB_FILE, RATINGS_FILE, TOURNAMENTS_FILE = "csv/calendar.csv", "csv/roster.csv", "csv/transfers.csv", "csv/matches.csv", "csv/ratings.csv", "csv/tournaments.csv"

def rating():
    st.header("📊 HLTV Rating 2.0")
    df_r = pd.read_csv(RATINGS_FILE)
    if df_r.empty:
        st.info("В базе еще нет команд. Введите первый матч, чтобы запустить расчет рейтинга!")
        return

    roster = pd.read_csv(ROSTER_FILE)
    lb = df_r.sort_values(by="rating", ascending=False).reset_index(drop=True)

    legend = """<style>
    .legend{display:flex;gap:14px;flex-wrap:wrap;margin-bottom:14px;font-family:Arial,sans-serif;font-size:12px;color:#a0aec0}
    .legend-item{display:flex;align-items:center;gap:6px}
    .legend-dot{width:10px;height:10px;border-radius:3px;display:inline-block}
    </style>
    <div class="legend">
      <div class="legend-item"><span class="legend-dot" style="background:#e4ae39;"></span>Tier-8 / 2 Stage инвайты</div>
      <div class="legend-item"><span class="legend-dot" style="background:#c0c0c0;"></span>Tier-1 / 1 Stage</div>
      <div class="legend-item"><span class="legend-dot" style="background:#cd7f32;"></span>Major</div>
      <div class="legend-item"><span class="legend-dot" style="background:#3a4568;"></span>Не проходит на Major</div>
    </div>"""
    st.components.v1.html(legend, height=50)

    def zone(pos):
        if pos <= 8: return "#e4ae39", "z8"
        if pos <= 16: return "#c0c0c0", "z16"
        if pos <= 32: return "#cd7f32", "z32"
        return "#3a4568", "zout"

    rows_html = ""
    for i, row in lb.iterrows():
        team = str(row["team"]).upper()
        rating_val = int(row["rating"])
        if not roster.empty:
            main_count = len(roster[(roster["team"].str.upper() == team) & (roster["status"].str.lower() == "main")])
        else:
            main_count = 0
        warn = "⚠️" if main_count < 5 else ""
        pos = i + 1
        zone_color, zone_cls = zone(pos)
        if pos == 1: medal = "🥇"
        elif pos == 2: medal = "🥈"
        elif pos == 3: medal = "🥉"
        else: medal = ""
        if pos in (1, 2, 3):
            pos_color = zone_color
        else:
            pos_color = "#728299"
        rows_html += f'''<div class="lb-row {zone_cls}">
          <div class="lb-pos" style="color:{pos_color};">{medal} #{pos}</div>
          <div class="lb-team">{team} <span class="lb-warn">{warn}</span></div>
          <div class="lb-rating">{rating_val}</div>
        </div>'''

    css = """<style>
    .lb-wrap{background:#171d2c;border:1px solid #262f4c;border-radius:10px;overflow:hidden;font-family:Arial,sans-serif}
    .lb-head{display:grid;grid-template-columns:80px 1fr 100px;gap:12px;padding:12px 18px;background:#0f1420;color:#728299;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px}
    .lb-row{display:grid;grid-template-columns:80px 1fr 100px;gap:12px;padding:12px 18px;align-items:center;border-top:1px solid #222b3e;position:relative}
    .lb-row:hover{background:#1d2540}
    .lb-row.z8{border-left:3px solid #e4ae39}
    .lb-row.z16{border-left:3px solid #c0c0c0}
    .lb-row.z32{border-left:3px solid #cd7f32}
    .lb-row.zout{border-left:3px solid #3a4568;opacity:.75}
    .lb-row.divider-top{border-top:2px solid #2a3350}
    .lb-pos{font-weight:800;font-size:14px}
    .lb-team{color:#fff;font-weight:700;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .lb-warn{margin-left:4px}
    .lb-rating{color:#28a745;font-weight:800;font-size:15px;text-align:right}
    @media (max-width:640px){
      .lb-head{display:none}
      .lb-row{grid-template-columns:55px 1fr 70px;gap:8px;padding:10px 12px}
      .lb-pos{font-size:12px}
      .lb-team{font-size:13px}
      .lb-rating{font-size:14px}
    }
    </style>"""

    html = css + '<div class="lb-wrap"><div class="lb-head"><div>Место</div><div>Команда</div><div style="text-align:right;">Очки</div></div>' + rows_html + '</div>'
    st.components.v1.html(html, height=len(lb) * 48 + 60)