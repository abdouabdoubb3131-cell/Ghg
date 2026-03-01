import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    HF_TOKEN: str = os.getenv("HF_TOKEN", "")
    DATASET_ID: str = os.getenv("DATASET_ID", "Abdouchdu/Abdou")
    DATASET_OWNER: str = os.getenv("DATASET_OWNER", "Abdouchdu")
    
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    # ✅ غيّرنا من int إلى str
    TELEGRAM_CHANNEL_ID: str = os.getenv("TELEGRAM_CHANNEL_ID", "-100")
    TELEGRAM_CHANNEL_NAME: str = os.getenv("TELEGRAM_CHANNEL_NAME", "")
    
    TEMP_DIR: str = os.getenv("TEMP_DIR", "/tmp/manga_downloads")
    DB_PATH: str = os.getenv("DB_PATH", "/tmp/manga_links.db")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    BATCH_SIZE: int = int(os.getenv("BATCH_SIZE", "5"))
    RETRY_ATTEMPTS: int = int(os.getenv("RETRY_ATTEMPTS", "3"))
    RETRY_DELAY: int = int(os.getenv("RETRY_DELAY", "5"))
    
    class Config:
        env_file = ".env"
    
    def validate(self):
        if not self.HF_TOKEN:
            raise ValueError("❌ HF_TOKEN غير موجود!")
        if not self.TELEGRAM_BOT_TOKEN:
            raise ValueError("❌ TELEGRAM_BOT_TOKEN غير موجود!")
        # ✅ غيّرنا الشرط
        if not self.TELEGRAM_CHANNEL_ID or self.TELEGRAM_CHANNEL_ID == "-100":
            raise ValueError("❌ TELEGRAM_CHANNEL_ID غير صحيح!")
        
        Path(self.TEMP_DIR).mkdir(parents=True, exist_ok=True)
        return True

settings = Settings()