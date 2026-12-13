import streamlit as st

st.title("تحلیل‌گر چهره و تخمین سن")
st.write("چهره‌های داخل عکس را پیدا می‌کند و سن ظاهری هر کدام را تخمین می‌زند. "
         "پردازش روی همان سروری انجام می‌شود که برنامه روی آن اجرا شده است.")

cards = [
    ("views/single_image.py", "🖼️ تحلیل یک تصویر", "یک عکس بارگذاری کنید و نتیجه را ببینید."),
    ("views/camera.py", "📷 دوربین", "با دوربین دستگاه عکس بگیرید."),
    ("views/batch.py", "🗂️ تحلیل گروهی", "چند عکس یا یک پوشه را یک‌جا تحلیل کنید."),
    ("views/reports.py", "📊 گزارش‌ها", "آمار، نمودار و دانلود خروجی."),
]
for column, (page, title, text) in zip(st.columns(len(cards)), cards):
    with column.container(border=True):
        st.subheader(title)
        st.write(text)
        st.page_link(page, label="باز کردن")

st.info("فقط عکس کسانی را تحلیل کنید که اجازه داده‌اند.")
