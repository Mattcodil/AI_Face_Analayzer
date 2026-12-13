"""Entry point:  streamlit run app.py"""
import streamlit as st

from modules import config
from ui.common import apply_style, init_state

st.set_page_config(page_title="تحلیل‌گر چهره", page_icon="🙂", layout="wide")
apply_style()
init_state()

pages = [
    st.Page("views/home.py", title="خانه", icon="🏠", default=True),
    st.Page("views/single_image.py", title="تحلیل یک تصویر", icon="🖼️", url_path="image"),
    st.Page("views/camera.py", title="دوربین", icon="📷", url_path="camera"),
    st.Page("views/batch.py", title="تحلیل گروهی", icon="🗂️", url_path="batch"),
    st.Page("views/reports.py", title="گزارش‌ها", icon="📊", url_path="reports"),
    st.Page("views/settings.py", title="تنظیمات", icon="⚙️", url_path="settings"),
    st.Page("views/about.py", title="راهنما و حریم خصوصی", icon="ℹ️", url_path="about"),
]
st.navigation(pages).run()
if config.PUBLIC_MODE:
    st.sidebar.caption("حالت عمومی: هیچ فایلی روی سرور ذخیره نمی‌شود.")
