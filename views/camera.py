import streamlit as st

from ui.common import analyze_cached, show_result

st.title("تحلیل با دوربین")
st.caption("دوربین فقط روی localhost یا آدرس HTTPS کار می‌کند و مرورگر از شما اجازه می‌خواهد.")
if st.toggle("روشن کردن دوربین"):
    shot = st.camera_input("عکس بگیرید")
    if shot is not None:
        show_result(analyze_cached("camera.jpg", shot.getvalue()))
