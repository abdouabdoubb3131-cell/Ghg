from sqlalchemy import create_engine, Column, String, Integer, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from config import settings
from logger import logger

Base = declarative_base()

class MangaLink(Base):
    __tablename__ = "manga_links"
    
    id = Column(Integer, primary_key=True)
    manga_name = Column(String(255), unique=True, index=True)
    chapter_name = Column(String(255))
    image_url = Column(String(512))
    file_id = Column(String(512), unique=True)
    message_id = Column(Integer)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    uploaded = Column(Boolean, default=False)

class Database:
    def __init__(self):
        self.engine = create_engine(f"sqlite:///{settings.DB_PATH}", echo=False)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        logger.info(f"✅ قاعدة البيانات جاهزة: {settings.DB_PATH}")
    
    def add_link(self, manga_name, chapter_name, file_id, message_id, image_url=""):
        session = self.Session()
        try:
            link = MangaLink(
                manga_name=manga_name,
                chapter_name=chapter_name,
                file_id=file_id,
                message_id=message_id,
                image_url=image_url,
                uploaded=True
            )
            session.add(link)
            session.commit()
            logger.success(f"✅ تم حفظ الرابط: {manga_name}/{chapter_name}")
            return True
        except Exception as e:
            logger.error(f"❌ خطأ في حفظ الرابط: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def get_all_links(self):
        session = self.Session()
        try:
            links = session.query(MangaLink).all()
            return links
        finally:
            session.close()
    
    def is_uploaded(self, manga_name):
        session = self.Session()
        try:
            link = session.query(MangaLink).filter(
                MangaLink.manga_name == manga_name
            ).first()
            return link is not None
        finally:
            session.close()

db = Database()