import streamlit as st
import pandas as pd

CALENDAR_FILE, ROSTER_FILE, TRANSFERS_FILE, DB_FILE, RATINGS_FILE, TOURNAMENTS_FILE = "csv/calendar.csv", "csv/roster.csv", "csv/transfers.csv", "csv/matches.csv", "csv/ratings.csv", "csv/tournaments.csv"


def calc_map_stats(df, team, maps_pool):
    t_up, stats = team.upper(), {}
    for mp in maps_pool:
        m_up, games, wins = mp.upper(), 0, 0
        for _, r in df.iterrows():
            is_a, is_b = str(r["team_a"]).upper() == t_up, str(r["team_b"]).upper() == t_up
            if not (is_a or is_b): continue
            played, won = False, False
            for mc, wc in [("map1", "map1_winner"), ("map2", "map2_winner"), ("map3", "map3_winner")]:
                if mc in r and str(r[mc]).upper() == m_up:
                    played = True
                    if wc in r and str(r[wc]).upper() == t_up: won = True
            if played:
                games += 1
                if won: wins += 1
        stats[mp] = {"games": games, "wins": wins, "losses": games - wins, "wr": round((wins / games) * 100, 1) if games else 0}
    return stats


def lich():
    st.header("⚔️ Личные встречи")
    df_h2h = pd.read_csv(DB_FILE)
    if df_h2h.empty:
        st.info("История пуста.")
        return

    teams = sorted(pd.unique(df_h2h[["team_a", "team_b"]].values.ravel("K")))
    c1, c2 = st.columns(2)
    with c1: t1 = st.selectbox("Команда 1", teams, index=0)
    with c2: t2 = st.selectbox("Команда 2", teams, index=min(1, len(teams) - 1))

    if t1 == t2:
        st.warning("Выберите две разные команды.")
        return

    res = df_h2h[((df_h2h["team_a"] == t1) & (df_h2h["team_b"] == t2)) | ((df_h2h["team_a"] == t2) & (df_h2h["team_b"] == t1))].sort_index(ascending=False)
    if res.empty:
        st.info(f"{t1} и {t2} ещё не встречались.")
    else:
        w1 = sum(1 for _, r in res.iterrows() if (r["team_a"] == t1 and r["p"] == 1) or (r["team_b"] == t1 and r["p"] == 0))
        w2 = len(res) - w1
        total = len(res)
        p1 = round(w1 / total * 100, 1)
        p2 = round(w2 / total * 100, 1)

        c1_color = "#28a745" if w1 > w2 else ("#dc3545" if w2 > w1 else "#a0aec0")
        c2_color = "#28a745" if w2 > w1 else ("#dc3545" if w1 > w2 else "#a0aec0")

        h2h_css = """<style>
        *{box-sizing:border-box}
        .h2h-wrap{background:#171d2c;border:1px solid #262f4c;border-radius:10px;padding:18px;font-family:Arial,sans-serif;margin-bottom:16px}
        .h2h-top{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-bottom:14px}
        .h2h-side{flex:1;text-align:center;min-width:0}
        .h2h-name{color:#fff;font-size:16px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-bottom:4px}
        .h2h-wins{font-size:34px;font-weight:900;line-height:1}
        .h2h-pct{color:#728299;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;margin-top:6px}
        .h2h-mid{color:#728299;font-size:14px;font-weight:800}
        .h2h-bar{height:8px;background:#0f1420;border-radius:4px;overflow:hidden;display:flex}
        .h2h-bar-a{background:#28a745;height:100%}
        .h2h-bar-b{background:#dc3545;height:100%}
        @media (max-width:640px){
          .h2h-name{font-size:13px}
          .h2h-wins{font-size:26px}
          .h2h-pct{font-size:10px}
        }
        </style>"""
        h2h_html = h2h_css + f'''<div class="h2h-wrap">
          <div class="h2h-top">
            <div class="h2h-side"><div class="h2h-name">{t1}</div><div class="h2h-wins" style="color:{c1_color};">{w1}</div><div class="h2h-pct">{p1}% побед</div></div>
            <div class="h2h-mid">VS</div>
            <div class="h2h-side"><div class="h2h-name">{t2}</div><div class="h2h-wins" style="color:{c2_color};">{w2}</div><div class="h2h-pct">{p2}% побед</div></div>
          </div>
          <div class="h2h-bar"><div class="h2h-bar-a" style="width:{p1}%;"></div><div class="h2h-bar-b" style="width:{p2}%;"></div></div>
        </div>'''
        st.components.v1.html(h2h_html, height=170)

        hist_css = """<style>
        *{box-sizing:border-box}
        .hh-list{font-family:Arial,sans-serif;display:flex;flex-direction:column;gap:6px}
        .hh-row{background:#171d2c;border:1px solid #262f4c;border-radius:8px;padding:10px 14px;border-left:3px solid #262f4c;display:flex;flex-direction:column;gap:8px}
        .hh-row.a-win{border-left-color:#28a745}
        .hh-row.b-win{border-left-color:#dc3545}
        .hh-main{display:grid;grid-template-columns:90px 1fr 54px 1fr 90px;gap:10px;align-items:center}
        .hh-date{color:#a0aec0;font-size:11px;font-weight:600}
        .hh-date span{color:#5a6a85;font-size:10px;}
        .hh-team{font-weight:700;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
        .hh-team.win{color:#fff}
        .hh-team.lose{color:#728299;font-weight:600}
        .hh-score{color:#e5e9f0;font-size:12px;font-weight:800;text-align:center;background:#0f1420;padding:3px 0;border-radius:4px;border:1px solid #262f4c}
        .hh-vrs{font-size:11px;font-weight:700;text-align:right;line-height:1.15}
        .hh-vrs span{display:block;font-size:10px;color:#5a6a85;font-weight:600;margin-top:1px}
        
        .hh-maps{display:flex;gap:6px;flex-wrap:wrap; border-top: 1px solid #222b3e; padding-top: 8px;}
        .hh-map-tag{font-size:11px;font-weight:700;padding:2px 8px;border-radius:4px;display:flex;align-items:center;gap:5px;background:#0f1420;border:1px solid #262f4c;color:#a0aec0;}
        .hh-map-tag.win{border-color:#1a472a;background:#172c1d;}
        .hh-map-tag.lose{border-color:#4a1f26;background:#2a1316;}
        .hh-map-res{font-size:10px;font-weight:900;}
        .hh-map-res.win{color:#28a745;}
        .hh-map-res.lose{color:#dc3545;}
        .hh-map-name{color:#e5e9f0;}
        
        .hh-pick-a { background: #e4ae39; color: #000; font-size: 9px; font-weight: 900; padding: 1px 4px; border-radius: 3px; margin-left: 4px; }
        .hh-pick-b { background: #6c757d; color: #fff; font-size: 9px; font-weight: 900; padding: 1px 4px; border-radius: 3px; margin-left: 4px; }
        .hh-decider { background: #4a5568; color: #fff; font-size: 9px; font-weight: 900; padding: 1px 4px; border-radius: 3px; margin-left: 4px; }

        @media (max-width:640px){
          .hh-main{grid-template-columns:1fr auto 1fr;grid-template-areas:"a s b" "t t t";gap:6px 8px}
          .hh-main .hh-team-a{grid-area:a;text-align:left;font-size:12px}
          .hh-main .hh-team-b{grid-area:b;text-align:right;font-size:12px}
          .hh-main .hh-score{grid-area:s;min-width:42px;font-size:11px}
          .hh-main .hh-date{grid-area:t;font-size:10px}
          .hh-main .hh-vrs{grid-area:t;text-align:right;font-size:10px}
        }
        </style>"""

        hist_html = hist_css + '<div class="hh-list">'
        for _, r in res.iterrows():
            a_is_t1 = str(r["team_a"]).upper() == t1.upper()
            winner_is_t1 = (a_is_t1 and int(r["p"]) == 1) or (not a_is_t1 and int(r["p"]) == 0)
            row_cls = "hh-row a-win" if winner_is_t1 else "hh-row b-win"
            ta_cls = "hh-team win" if winner_is_t1 else "hh-team lose"
            tb_cls = "hh-team lose" if winner_is_t1 else "hh-team win"
            ca = int(r.get("change_a", 0)); cb = int(r.get("change_b", 0))
            ca_s = f"+{ca}" if ca > 0 else str(ca)
            cb_s = f"+{cb}" if cb > 0 else str(cb)
            ca_col = "#28a745" if ca > 0 else ("#dc3545" if ca < 0 else "#728299")
            cb_col = "#28a745" if cb > 0 else ("#dc3545" if cb < 0 else "#728299")
            m_date = str(r.get("date", "-"))
            t_n = str(r.get("tournament_name", "Без турнира"))
            s_name = str(r.get("stage_name", "МАТЧ")).upper()
            
            maps_played = []
            for mc, wc in [("map1", "map1_winner"), ("map2", "map2_winner"), ("map3", "map3_winner"), ("map4", "map4_winner"), ("map5", "map5_winner")]:
                if mc in r and pd.notna(r[mc]) and str(r[mc]).strip() not in ("", "Нет", "None"):
                    m_name = str(r[mc]).strip()
                    w_team = str(r[wc])
                    
                    if w_team.upper() == t1.upper():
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
                    tag_html = '<span class="hh-decider">D</span>'
                elif pick_by == "A":
                    if str(r["team_a"]).upper() == t1.upper():
                        tag_html = '<span class="hh-pick-a">P</span>'
                    else:
                        tag_html = '<span class="hh-pick-b">P</span>'
                elif pick_by == "B":
                    if str(r["team_b"]).upper() == t1.upper():
                        tag_html = '<span class="hh-pick-a">P</span>'
                    else:
                        tag_html = '<span class="hh-pick-b">P</span>'
                    
                m_tags.append(f'<div class="hh-map-tag {mp["res_cls"]}"><span class="hh-map-res {mp["res_cls"]}">{mp["res_txt"]}</span><span class="hh-map-name">{mp["name"]}</span>{tag_html}</div>')
            
            maps_html = ""
            if m_tags:
                maps_html = f'<div class="hh-maps">{"".join(m_tags)}</div>'

            hist_html += f'''<div class="{row_cls}">
              <div class="hh-main">
                  <div class="hh-date">{m_date}<br><span>{t_n} · {s_name}</span></div>
                  <div class="{ta_cls} hh-team-a">{r["team_a"]}</div>
                  <div class="hh-score">{int(r["score_a"])}:{int(r["score_b"])}</div>
                  <div class="{tb_cls} hh-team-b">{r["team_b"]}</div>
                  <div class="hh-vrs" style="color:{ca_col};">{ca_s}<span style="color:{cb_col};">{cb_s}</span></div>
              </div>
              {maps_html}
            </div>'''
        hist_html += '</div>'
        st.components.v1.html(hist_html, height=len(res) * 105 + 60, scrolling=True)

    # ВОЗВРАЩЕННЫЙ БЛОК СРАВНЕНИЯ КАРТ
    st.write("---")
    st.write("### 🗺️ Сравнение карт по винрейту")
    mp_pool = ["Mirage", "Dust2", "Ancient", "Anubis", "Inferno"]
    s1, s2 = calc_map_stats(df_h2h, t1, mp_pool), calc_map_stats(df_h2h, t2, mp_pool)

    def wc(wr, g):
        if g == 0: return "#3a4568"
        if wr >= 60: return "#28a745"
        if wr >= 40: return "#ffc107"
        return "#dc3545"

    css = """<style>
    *{box-sizing:border-box}
    .maps-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px;margin-bottom:20px;font-family:Arial,sans-serif}
    .map-card{background:linear-gradient(145deg,#1a2138 0%,#131829 100%);border:1px solid #2a3350;border-radius:10px;padding:16px 18px}
    .map-title{color:#fff;font-size:16px;font-weight:700;text-align:center;margin-bottom:14px;border-bottom:1px solid #2a3350;padding-bottom:10px}
    .teams-row{display:flex;justify-content:space-between;gap:12px}
    .team-col{flex:1;text-align:center;min-width:0}
    .team-name{color:#a0aec0;font-size:12px;font-weight:700;text-transform:uppercase;margin-bottom:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .wr-big{font-size:26px;font-weight:800;line-height:1;margin-bottom:6px}
    .wr-bar{height:5px;background:#0f1420;border-radius:3px;overflow:hidden;margin-bottom:8px}
    .wr-bar-fill{height:100%;border-radius:3px}
    .wl-mini{font-size:11px;color:#728299}
    .wl-mini .w{color:#28a745;font-weight:700}
    .wl-mini .l{color:#dc3545;font-weight:700}
    .no-data{color:#5a6a85;font-size:12px;font-style:italic;text-align:center;padding:10px 0}
    @media (max-width:640px){
      .maps-grid{grid-template-columns:1fr;gap:10px}
      .map-card{padding:12px 14px}
      .map-title{font-size:14px;margin-bottom:10px;padding-bottom:8px}
      .team-name{font-size:10px}
      .wr-big{font-size:22px}
      .wl-mini{font-size:10px}
    }
    </style>"""
    html = css + '<div class="maps-grid">'
    for mp in mp_pool:
        d1, d2 = s1[mp], s2[mp]
        html += f'<div class="map-card"><div class="map-title">{mp}</div><div class="teams-row">'
        for tn, d in [(t1, d1), (t2, d2)]:
            c = wc(d["wr"], d["games"])
            if d["games"] == 0:
                html += f'<div class="team-col"><div class="team-name">{tn}</div><div class="no-data">Нет игр</div></div>'
            else:
                html += f'<div class="team-col"><div class="team-name">{tn}</div><div class="wr-big" style="color:{c};">{d["wr"]}%</div><div class="wr-bar"><div class="wr-bar-fill" style="width:{int(d["wr"])}%;background:{c};"></div></div><div class="wl-mini"><span class="w">{d["wins"]}W</span> / <span class="l">{d["losses"]}L</span></div></div>'
        html += '</div></div>'
    html += '</div>'
    st.components.v1.html(html, height=len(mp_pool) * 260 + 60)