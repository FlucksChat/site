import streamlit as st
from pages.adm import render_admin_page 
from pages.trans import trans
from pages.tournament import tour
from pages.profile import profile
from pages.lich import lich
from pages.history import history
from pages.rating import rating
from pages.vvod import vvod


st.set_page_config(page_title="hltv.org", layout="centered")
st.markdown('<style>div[data-testid="stSidebarNav"] {display: none;}</style>', unsafe_allow_html=True)
menu = st.sidebar.radio("Навигация", ["Ввод матча", "Рейтинг команд", "История игр", "Личные встречи", "Профиль команды", "Турниры", "Трансферы", "Администрирование"])
if menu == "Ввод матча":vvod()
elif menu == "Рейтинг команд":rating()
elif menu == "История игр":history()
elif menu == "Личные встречи":lich()
elif menu == "Профиль команды":profile()
elif menu == "Турниры":tour()
elif menu == "Трансферы":trans()
elif menu == "Администрирование":render_admin_page()