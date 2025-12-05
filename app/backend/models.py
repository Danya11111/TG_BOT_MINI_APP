"""
SQLAlchemy модели для базы данных
"""
from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from pgvector.sqlalchemy import Vector

Base = declarative_base()


class Item(Base):
    """Модель товара"""
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    article = Column(Text, nullable=False, index=True)
    image_path = Column(String(500), nullable=False)
    embedding = Column(Vector(768), nullable=False)

    def to_dict(self):
        """Преобразование в словарь"""
        return {
            "id": self.id,
            "article": self.article,
            "image_path": self.image_path,
            "image_url": f"/images/{self.image_path.split('/')[-1]}"
        }

