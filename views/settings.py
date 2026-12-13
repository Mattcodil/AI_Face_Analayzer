import streamlit as st

from modules import config

st.title("تنظیمات")
settings = st.session_state["settings"]
DEFAULTS = {"min_confidence": config.DEFAULT_MIN_CONFIDENCE, "min_face_size": config.DEFAULT_MIN_FACE_SIZE}


def store(name):
    settings[name] = st.session_state[f"widget_{name}"]


def reset():
    settings.update(DEFAULTS)
    for name, value in DEFAULTS.items():
        st.session_state[f"widget_{name}"] = value


# Widget state is dropped when the user leaves the page, so restore it from `settings`.
for name in DEFAULTS:
    st.session_state.setdefault(f"widget_{name}", settings[name])

st.slider("حداقل اطمینان تشخیص چهره", 0.90, 0.99, step=0.01,
          key="widget_min_confidence", on_change=store, args=("min_confidence",),
          help="عدد بالاتر یعنی تشخیص‌های اشتباه کمتر، اما احتمال جا افتادن چهره بیشتر.")
st.slider("حداقل اندازه‌ی چهره (پیکسل)", 20, 200, step=5,
          key="widget_min_face_size", on_change=store, args=("min_face_size",),
          help="چهره‌های کوچک‌تر نادیده گرفته می‌شوند چون تخمین سن آن‌ها دقیق نیست. "
               f"اندازه روی تصویری سنجیده می‌شود که ضلع بزرگش حداکثر {config.MAX_SIDE} پیکسل است.")

st.button("بازگشت به پیش‌فرض", on_click=reset)
st.caption("تنظیمات تا پایان همین نشست مرورگر باقی می‌ماند.")
