import hashlib

import streamlit as st

from modules import config, image_processor, report_generator

STYLE = """
<style>
[data-testid="stMainBlockContainer"], [data-testid="stSidebarContent"] {
    direction: rtl; text-align: right; font-family: Vazirmatn, Tahoma, sans-serif;
}
[data-testid="stMainBlockContainer"] :is(h1,h2,h3,h4,p,li,label) { text-align: right; }
/* These widgets compute positions left-to-right. */
[data-testid="stSlider"], [data-testid="stDataFrame"], [data-testid="stVegaLiteChart"], code, pre {
    direction: ltr;
}
[data-testid="stSlider"] [data-testid="stWidgetLabel"] { direction: rtl; }
</style>
"""


def apply_style():
    st.markdown(STYLE, unsafe_allow_html=True)


def init_state():
    st.session_state.setdefault("settings", {
        "min_confidence": config.DEFAULT_MIN_CONFIDENCE,
        "min_face_size": config.DEFAULT_MIN_FACE_SIZE,
    })
    st.session_state.setdefault("history", {})  # key -> report rows of this session


def analyze(name: str, data: bytes = None, path=None):
    settings = st.session_state["settings"]
    result = image_processor.process_image(
        name, data=data, path=path,
        min_confidence=settings["min_confidence"], min_size=settings["min_face_size"])
    if not result.error:
        content = data if data is not None else str(path).encode()
        key = hashlib.sha256(content + name.encode()).hexdigest()
        st.session_state["history"][key] = report_generator.to_rows([result])
    return result


def analyze_cached(name: str, data: bytes):
    """Avoid re-running the models every time Streamlit reruns the page."""
    key = (hashlib.sha256(data).hexdigest(), name, tuple(st.session_state["settings"].values()))
    cached = st.session_state.get("last_result")
    if not cached or cached[0] != key:
        with st.spinner("در حال تحلیل… (اولین اجرا ممکن است چند دقیقه طول بکشد)"):
            cached = (key, analyze(name, data=data))
        # Failures are not cached, so the next rerun can retry.
        st.session_state["last_result"] = None if cached[1].error else cached
    return cached[1]


COLUMN_LABELS = {"file": "فایل", "status": "وضعیت", "face": "چهره", "age": "سن", "group": "گروه سنی",
                 "confidence": "اطمینان", "x": "X", "y": "Y", "w": "عرض", "h": "ارتفاع"}


def show_table(frame):
    st.dataframe(frame, hide_index=True, width="stretch", column_config=COLUMN_LABELS, placeholder="—")


def show_result(result):
    if result.error:
        st.error(result.error)
        return
    st.image(result.annotated, width="stretch")
    if not result.faces:
        st.warning("چهره‌ای پیدا نشد. یک تصویر واضح و روشن، با چهره‌ی روبه‌رو امتحان کنید.")
        return
    st.success(f"{len(result.faces)} چهره در {result.seconds} ثانیه تحلیل شد.")
    for column, face in zip(st.columns(len(result.faces[:4])), result.faces[:4]):
        column.metric(f"چهره‌ی {face.number} ({face.group})", f"{face.age} سال")
    rows = report_generator.to_rows([result])
    show_table(report_generator.to_dataframe(rows))
    download_buttons(rows, "result")
    st.caption("سن نمایش‌داده‌شده «سن ظاهری» و تقریبی است و نباید مبنای هیچ تصمیمی باشد.")


def download_buttons(rows: list, prefix: str):
    first, second = st.columns(2)
    first.download_button("دانلود CSV", report_generator.to_csv_bytes(rows), f"{prefix}.csv",
                          "text/csv", key=f"{prefix}_csv", width="stretch")
    second.download_button("دانلود JSON", report_generator.to_json_bytes(rows), f"{prefix}.json",
                           "application/json", key=f"{prefix}_json", width="stretch")
