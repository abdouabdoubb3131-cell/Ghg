import tarfile
import zipfile
import os
from pathlib import Path
from config import settings
from logger import logger

class ArchiveExtractor:
    @staticmethod
    def extract(archive_path: str, extract_to: str = None) -> str:
        try:
            if extract_to is None:
                extract_to = os.path.join(settings.TEMP_DIR, Path(archive_path).stem)
            
            Path(extract_to).mkdir(parents=True, exist_ok=True)
            
            logger.info(f"📂 جاري فك الضغط: {os.path.basename(archive_path)}...")
            
            if archive_path.endswith('.tar.gz'):
                with tarfile.open(archive_path, 'r:gz') as tar:
                    tar.extractall(path=extract_to)
            
            elif archive_path.endswith('.zip'):
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    zip_ref.extractall(path=extract_to)
            
            else:
                raise ValueError("صيغة الملف غير مدعومة!")
            
            logger.success(f"✅ تم فك الضغط إلى: {extract_to}")
            return extract_to
        
        except Exception as e:
            logger.error(f"❌ خطأ في فك الضغط: {e}")
            return None
    
    @staticmethod
    def get_images(directory: str) -> list:
        try:
            images = []
            for root, dirs, files in os.walk(directory):
                for file in sorted(files):
                    if file.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                        full_path = os.path.join(root, file)
                        images.append(full_path)
            
            logger.info(f"📸 وجدت {len(images)} صورة")
            return images
        
        except Exception as e:
            logger.error(f"❌ خطأ في البحث عن الصور: {e}")
            return []