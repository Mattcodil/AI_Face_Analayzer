import pandas as pd
import streamlit as st

from modules import config, report_generator
from ui.common import download_buttons, show_table

st.title("گزارش‌ها")
rows = [row for group in st.session_state["history"].values() for row in group]

st.subheader("این نشست")
if not rows:
    st.info("هنوز تصویری تحلیل نکرده‌اید.")
else:
    summary = report_generator.summarize(rows)
    labels = {"images": "تصویر", "faces": "چهره", "average_age": "میانگین سن",
              "min_age": "کمترین سن", "max_age": "بیشترین سن"}
    for column, (key, label) in zip(st.columns(len(labels)), labels.items()):
        column.metric(label, "—" if summary[key] is None else summary[key])
    frame = report_generator.to_dataframe(rows)
    ages = frame["age"].dropna()
    if not ages.empty:
        decades = (ages // 10 * 10).astype(int).value_counts().sort_index()
        chart = pd.DataFrame({"تعداد": decades.values},
                             index=[f"{d:02d}-{d + 9:02d}" for d in decades.index])
        st.caption("توزیع سنی")
        st.bar_chart(chart)
    show_table(frame)
    download_buttons(rows, "session")
    if st.button("پاک کردن تاریخچه‌ی این نشست"):
        st.session_state["history"] = {}
        st.session_state.pop("batch_rows", None)
        st.rerun()

if not config.PUBLIC_MODE:
    st.subheader("گزارش‌های ذخیره‌شده")
    reports = report_generator.list_reports()
    if not reports:
        st.info("گزارش ذخیره‌شده‌ای وجود ندارد.")
    else:
        chosen = st.selectbox("انتخاب گزارش", reports, format_func=lambda p: p.name)
        try:
            show_table(pd.read_csv(chosen, encoding="utf-8-sig"))
        except (OSError, ValueError):
            st.error("خواندن گزارش ممکن نشد.")
        else:
            first, second = st.columns(2)
            first.download_button("دانلود", chosen.read_bytes(), chosen.name, "text/csv", width="stretch")
            if second.button("حذف این گزارش", width="stretch"):
                chosen.unlink(missing_ok=True)
                st.rerun()
