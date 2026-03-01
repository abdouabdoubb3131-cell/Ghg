import os
import asyncio
from pathlib import Path
from config import settings
from logger import logger
from hf_downloader import HFDownloader
from archive_extractor import ArchiveExtractor
from telegram_uploader import TelegramUploader
from database import db

class MangaSyncEngine:
    def __init__(self):
        self.hf_downloader = HFDownloader()
        self.telegram_uploader = TelegramUploader()
        self.extractor = ArchiveExtractor()
    
    async def sync_manga(self, archive_name: str, test_mode: bool = False):
        try:
            logger.info(f"🚀 بدء المزامنة: {archive_name}")
            
            manga_name = Path(archive_name).stem
            if db.is_uploaded(manga_name) and not test_mode:
                logger.warning(f"⏭️ تم تحميل {manga_name} من قبل")
                return
            
            logger.info("📥 المرحلة 1: التحميل...")
            archive_path = self.hf_downloader.download_file(archive_name)
            if not archive_path:
                logger.error(f"❌ فشل التحميل: {archive_name}")
                return
            
            logger.info("📂 المرحلة 2: فك الضغط...")
            extract_dir = self.extractor.extract(archive_path)
            if not extract_dir:
                logger.error(f"❌ فشل فك الضغط")
                return
            
            logger.info("📸 المرحلة 3: جمع الصور...")
            images = self.extractor.get_images(extract_dir)
            if not images:
                logger.warning(f"⚠️ لا توجد صور في {manga_name}")
                return
            
            if test_mode:
                images = images[:5]
                logger.info(f"🧪 وضع الاختبار: سيتم رفع {len(images)} صور فقط")
            
            logger.info(f"📤 المرحلة 4: الرفع على Telegram ({len(images)} صورة)...")
            
            chapter_names = {}
            for image_path in images:
                parts = image_path.split(os.sep)
                chapter = "فصل عام" if len(parts) < 2 else parts[-2]
                
                if chapter not in chapter_names:
                    chapter_names[chapter] = []
                chapter_names[chapter].append(image_path)
            
            total_uploaded = 0
            for chapter, chapter_images in chapter_names.items():
                logger.info(f"📚 جاري رفع الفصل: {chapter}")
                results = await self.telegram_uploader.upload_images_batch(
                    chapter_images,
                    manga_name,
                    chapter,
                    delay=0.5
                )
                successful = sum(1 for r in results if r.get("success"))
                total_uploaded += successful
                logger.info(f"✅ تم رفع {successful}/{len(chapter_images)} من {chapter}")
            
            logger.success(f"🎉 انتهت المزامنة: {manga_name} ({total_uploaded} صورة)")
            
            self._cleanup(archive_path, extract_dir)
        
        except Exception as e:
            logger.error(f"❌ خطأ في المزامنة: {e}")
    
    async def sync_all(self, limit: int = None, test_mode: bool = False):
        try:
            archives = self.hf_downloader.get_archive_files()
            
            if not archives:
                logger.warning("⚠️ لم يتم العثور على ملفات")
                return
            
            if limit:
                archives = archives[:limit]
            
            logger.info(f"📊 سيتم معالجة {len(archives)} مانجا")
            
            for i, archive in enumerate(archives, 1):
                logger.info(f"\n{'='*60}")
                logger.info(f"({i}/{len(archives)}) جاري المعالجة...")
                logger.info(f"{'='*60}")
                
                await self.sync_manga(archive, test_mode=test_mode)
                
                if i < len(archives):
                    logger.info("⏳ تأخير 5 ثوان قبل المانجا التالية...")
                    await asyncio.sleep(5)
        
        except Exception as e:
            logger.error(f"❌ خطأ في المزامنة الكلية: {e}")
    
    @staticmethod
    def _cleanup(archive_path: str, extract_dir: str):
        try:
            import shutil
            if os.path.exists(archive_path):
                os.remove(archive_path)
            if os.path.exists(extract_dir):
                shutil.rmtree(extract_dir)
            logger.info("🧹 تم تنظيف الملفات المؤقتة")
        except Exception as e:
            logger.warning(f"⚠️ خطأ في التنظيف: {e}")

async def main():
    settings.validate()
    
    engine = MangaSyncEngine()
    
    logger.info("🔍 اختبار الاتصال...")
    is_connected = await engine.telegram_uploader.test_connection()
    
    if not is_connected:
        logger.error("❌ لا يمكن الاتصال بـ Telegram")
        return
    
    logger.info("🧪 بدء الاختبار...")
    await engine.sync_all(limit=1, test_mode=True)
    
    logger.success("✅ انتهى الاختبار!")

if __name__ == "__main__":
    asyncio.run(main())