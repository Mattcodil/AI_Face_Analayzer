import streamlit as st

from modules import config, folder_scanner, report_generator
from ui.common import analyze, download_buttons, show_table

st.title("تحلیل گروهی")


def run_batch(items):
    """items: list of (name, keyword arguments for analyze)."""
    if len(items) > config.MAX_BATCH_FILES:
        st.warning(f"فقط {config.MAX_BATCH_FILES} فایل اول تحلیل می‌شود.")
        items = items[:config.MAX_BATCH_FILES]
    progress = st.progress(0.0, text="شروع تحلیل…")
    results = []
    for index, (name, kwargs) in enumerate(items, start=1):
        progress.progress((index - 1) / len(items), text=f"{index} از {len(items)}: {name}")
        result = analyze(name, **kwargs)
        result.annotated = None  # keep memory small
        results.append(result)
    progress.progress(1.0, text="تمام شد")
    st.session_state["batch_rows"] = report_generator.to_rows(results)


sources = ["بارگذاری فایل"] + ([] if config.PUBLIC_MODE else ["پوشه‌ی سرور"])
source = st.radio("منبع تصاویر", sources, horizontal=True)

if source == "بارگذاری فایل":
    files = st.file_uploader("چند تصویر انتخاب کنید", accept_multiple_files=True,
                             type=[e.lstrip(".") for e in config.ALLOWED_EXTENSIONS])
    if st.button("شروع تحلیل", type="primary", disabled=not files):
        run_batch([(f.name, {"data": f.getvalue()}) for f in files])
else:
    st.write("تصاویر را داخل این پوشه قرار دهید:")
    st.code(str(config.INPUT_DIR))
    subfolder = st.text_input("زیرپوشه (اختیاری)")
    recursive = st.checkbox("زیرپوشه‌ها هم بررسی شوند", value=True)
    if st.button("اسکن و تحلیل", type="primary"):
        try:
            paths = folder_scanner.scan_folder(subfolder, recursive)
        except (ValueError, OSError) as exc:
            st.error(str(exc))
        else:
            if paths:
                run_batch([(p.relative_to(config.INPUT_DIR).as_posix(), {"path": p}) for p in paths])
            else:
                st.session_state.pop("batch_rows", None)
                st.warning("تصویری در این پوشه پیدا نشد.")

rows = st.session_state.get("batch_rows")
if rows:
    st.subheader("نتیجه")
    show_table(report_generator.to_dataframe(rows))
    download_buttons(rows, "batch")
    if not config.PUBLIC_MODE and st.button("ذخیره‌ی گزارش روی سرور"):
        try:
            st.success(f"ذخیره شد: {report_generator.save_report(rows).name}")
        except OSError:
            st.error("ذخیره‌ی گزارش ممکن نشد.")
