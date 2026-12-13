import streamlit as st

from modules import config
from ui.common import analyze_cached, show_result

st.title("تحلیل یک تصویر")
uploaded = st.file_uploader("یک تصویر انتخاب کنید",
                            type=[e.lstrip(".") for e in config.ALLOWED_EXTENSIONS])
if uploaded is None:
    st.info("قالب‌های مجاز: JPG، PNG، BMP و WEBP.")
else:
    show_result(analyze_cached(uploaded.name, uploaded.getvalue()))
