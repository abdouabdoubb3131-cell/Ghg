from huggingface_hub import HfApi, list_files_info
from pathlib import Path
import os
from config import settings
from logger import logger
from typing import List

class HFDownloader:
    def __init__(self):
        self.api = HfApi(token=settings.HF_TOKEN)
        self.dataset_id = settings.DATASET_ID
        logger.info(f"🔗 تم الاتصال بـ Hugging Face Dataset: {self.dataset_id}")
    
    def get_archive_files(self) -> List[str]:
        try:
            logger.info(f"📋 جاري جلب قائمة الملفات من {self.dataset_id}...")
            
            files = list_files_info(
                repo_id=self.dataset_id,
                repo_type="dataset",
                token=settings.HF_TOKEN
            )
            
            archives = [f.rfilename for f in files if f.rfilename.endswith(('.tar.gz', '.zip'))]
            logger.info(f"✅ وجدت {len(archives)} ملف مضغوط")
            return archives
        
        except Exception as e:
            logger.error(f"❌ خطأ في جلب قائمة الملفات: {e}")
            return []
    
    def download_file(self, filename: str) -> str:
        try:
            logger.info(f"⬇️ جاري تحميل: {filename}...")
            
            file_path = self.api.hf_hub_download(
                repo_id=self.dataset_id,
                filename=filename,
                repo_type="dataset",
                cache_dir=settings.TEMP_DIR,
                resume_download=True
            )
            
            logger.success(f"✅ تم تحميل: {filename}")
            return file_path
        
        except Exception as e:
            logger.error(f"❌ خطأ في تحميل {filename}: {e}")
            return None