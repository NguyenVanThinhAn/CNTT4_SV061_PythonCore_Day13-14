from app.database import Base
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.schemas.orders import OrderStatus


class OrderModel(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_code = Column(String(20), nullable=False, unique=True)
    customer_name = Column(String(100), nullable=False)
    total_amount = Column(Float, default=0.0)
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)
    created_at = Column(DateTime)

    order_items = relationship("OrderItemModel", back_populates="order", cascade="all, delete-orphan")