from telegram import Bot
from telegram.error import TelegramError
import asyncio
from pathlib import Path
from config import settings
from logger import logger
from database import db

class TelegramUploader:
    def __init__(self):
        try:
            self.bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
            self.channel_id = settings.TELEGRAM_CHANNEL_ID
            logger.info(f"🤖 تم تهيئة Telegram Bot")
        except Exception as e:
            logger.error(f"❌ خطأ في تهيئة البوت: {e}")
            self.bot = None
    
    async def upload_image(self, image_path: str, manga_name: str, chapter_name: str) -> dict:
        """رفع صورة واحدة"""
        try:
            if not self.bot:
                return {"success": False, "error": "البوت غير مهيأ"}
            
            logger.info(f"📤 جاري رفع: {Path(image_path).name}...")
            
            with open(image_path, 'rb') as photo:
                message = await self.bot.send_photo(
                    chat_id=self.channel_id,
                    photo=photo,
                    caption=f"📖 {manga_name}\n📄 {chapter_name}\n🖼️ {Path(image_path).name}",
                    read_timeout=30,
                    write_timeout=30,
                    connect_timeout=10,
                    pool_timeout=10
                )
            
            file_id = message.photo[-1].file_id
            message_id = message.message_id
            
            db.add_link(
                manga_name=manga_name,
                chapter_name=chapter_name,
                file_id=file_id,
                message_id=message_id,
                image_url=image_path
            )
            
            logger.success(f"✅ تم رفع: {Path(image_path).name}")
            return {
                "success": True,
                "file_id": file_id,
                "message_id": message_id
            }
        
        except TelegramError as e:
            logger.error(f"❌ خطأ Telegram: {e}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            logger.error(f"❌ خطأ في الرفع: {e}")
            return {"success": False, "error": str(e)}
    
    async def upload_images_batch(self, images: list, manga_name: str, chapter_name: str, delay: int = 1):
        """رفع مجموعة من الصور مع تأخير بينها"""
        results = []
        for i, image_path in enumerate(images, 1):
            logger.info(f"📊 {i}/{len(images)}")
            result = await self.upload_image(image_path, manga_name, chapter_name)
            results.append(result)
            
            if i < len(images):
                await asyncio.sleep(delay)
        
        return results
    
    async def test_connection(self) -> bool:
        """اختبار الاتصال بـ Telegram"""
        try:
            if not self.bot:
                logger.error("❌ البوت غير مهيأ!")
                return False
            
            logger.info("🔍 جاري اختبار الاتصال بـ Telegram...")
            
            me = await self.bot.get_me()
            
            logger.success(f"✅ متصل بـ Telegram: @{me.username}")
            logger.info(f"📌 معرف البوت: {me.id}")
            logger.info(f"📌 اسم البوت: {me.first_name}")
            
            return True
        
        except TelegramError as e:
            logger.error(f"❌ خطأ Telegram: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ خطأ الاتصال: {e}")
            import traceback
            traceback.print_exc()
            return False