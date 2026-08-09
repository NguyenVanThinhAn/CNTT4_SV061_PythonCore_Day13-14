from app.database import Base
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship


class CategoryModel(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True)
    description = Column(String(500))

    products = relationship("ProductModel", back_populates="category", cascade="all, delete-orphan")