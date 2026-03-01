import streamlit as st
import asyncio
from main import MangaSyncEngine
from database import db
from logger import logger
from config import settings

st.set_page_config(page_title="🎨 Manga Telegram CDN", layout="wide")

st.title("🎨 محرك مزامنة المانجا على Telegram")
st.markdown("---")

try:
    settings.validate()
except ValueError as e:
    st.error(f"❌ خطأ في الإعدادات: {e}")
    st.stop()

with st.sidebar:
    st.title("⚙️ الإعدادات")
    
    mode = st.radio(
        "اختر الوضع:",
        ["🔄 المزامنة التلقائية", "📁 مزامنة يدوية", "📊 عرض الروابط"]
    )

engine = MangaSyncEngine()

if mode == "🔄 المزامنة التلقائية":
    st.header("🔄 المزامنة التلقائية")
    
    st.info("⚠️ ملاحظة: هذا قد يستغرق وقتاً طويلاً لأن الملفات كبيرة جداً!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        limit = st.slider("عدد المانجا:", 1, 20, 1)
    
    with col2:
        test_mode = st.checkbox("وضع الاختبار (صور محدودة فقط)", value=True)
    
    if st.button("🚀 ابدأ المزامنة", key="auto_sync"):
        try:
            progress_container = st.container()
            status_text = st.empty()
            
            status_text.info("⏳ جاري البدء...")
            progress_container.info("📊 تابع التقدم في الـ Logs أسفله")
            
            with st.spinner(f"⏳ جاري معالجة {limit} مانجا..."):
                asyncio.run(engine.sync_all(limit=limit, test_mode=test_mode))
            
            status_text.success("✅ انتهت المزامنة بنجاح!")
        except Exception as e:
            status_text.error(f"❌ خطأ: {e}")

elif mode == "📁 مزامنة يدوية":
    st.header("📁 مزامنة يدوية")
    
    st.info("⚡ اختر مانجا واحدة وقم برفعها")
    
    try:
        archives = engine.hf_downloader.get_archive_files()
        
        if archives:
            selected_archive = st.selectbox("اخ��ر مانجا:", archives)
            
            col1, col2 = st.columns(2)
            with col1:
                test_mode = st.checkbox("وضع الاختبار (5 صور فقط)", value=True)
            
            with col2:
                delay = st.slider("التأخير بين الصور (ثانية):", 0.5, 5.0, 1.0)
            
            if st.button("📤 رفع المانجا المختارة", key="manual_sync"):
                try:
                    with st.spinner(f"⏳ جاري رفع {selected_archive}..."):
                        asyncio.run(engine.sync_manga(selected_archive, test_mode=test_mode))
                    st.success("✅ تم الرفع بنجاح!")
                except Exception as e:
                    st.error(f"❌ خطأ: {e}")
        else:
            st.warning("⚠️ لم يتم العثور على ملفات")
    except Exception as e:
        st.error(f"❌ خطأ في جلب الملفات: {e}")

elif mode == "📊 عرض الروابط":
    st.header("📊 الروابط المحفوظة")
    
    try:
        links = db.get_all_links()
        
        if links:
            st.success(f"✅ إجمالي الروابط المحفوظة: {len(links)}")
            
            # عرض الجدول
            data = []
            for link in links:
                data.append({
                    "🎨 المانجا": link.manga_name,
                    "📄 الفصل": link.chapter_name,
                    "📌 معرف الملف": link.file_id[:15] + "...",
                    "💬 رقم الرسالة": link.message_id,
                    "⏰ الوقت": link.uploaded_at.strftime("%Y-%m-%d %H:%M")
                })
            
            st.dataframe(data, use_container_width=True)
            
            # تحميل CSV
            csv = "المانجا,الفصل,معرف الملف,رقم الرسالة,الوقت\n"
            for link in links:
                csv += f"{link.manga_name},{link.chapter_name},{link.file_id},{link.message_id},{link.uploaded_at}\n"
            
            st.download_button(
                label="📥 تحميل CSV",
                data=csv,
                file_name="manga_links.csv",
                mime="text/csv"
            )
        else:
            st.info("ℹ️ لا توجد روابط محفوظة بعد\n\nابدأ بـ المزامنة أولاً!")
    except Exception as e:
        st.error(f"❌ خطأ: {e}")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; font-size: 11px;'>
    🎨 <b>Manga Telegram CDN</b> | ✅ جاهز للعمل
    <br>
    💡 اختر وضع من القائمة الجانبية وابدأ!
</div>
""", unsafe_allow_html=True)