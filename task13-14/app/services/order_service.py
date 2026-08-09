from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from app.models.orders import OrderModel
from app.models.order_items import OrderItemModel
from app.models.products import ProductModel
from app.schemas.orders import OrderCreate, OrderStatus


def _generate_order_code(db: Session) -> str:
    count = db.query(OrderModel).count()
    return f"ORD{count + 1:03d}"


def get_order_by_id(db: Session, order_id: int) -> Optional[OrderModel]:
    return db.query(OrderModel).filter(OrderModel.id == order_id).first()


def create_order(db: Session, order_in: OrderCreate) -> OrderModel:
    try:
        total_amount = 0.0
        order_items: list[OrderItemModel] = []

        for item in order_in.items:
            product = db.query(ProductModel).filter(ProductModel.id == item.product_id).first()
            if not product:
                from fastapi import HTTPException, status
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Sản phẩm có product_id = {item.product_id} không tồn tại trong hệ thống!"
                )

            if product.stock_quantity < item.quantity:
                from fastapi import HTTPException, status
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Sản phẩm '{product.name}' không đủ tồn kho (còn {product.stock_quantity}, yêu cầu {item.quantity})"
                )

            unit_price = product.price
            total_amount += unit_price * item.quantity

            order_items.append(
                OrderItemModel(
                    product_id=product.id,
                    quantity=item.quantity,
                    unit_price=unit_price
                )
            )

        new_order = OrderModel(
            order_code=_generate_order_code(db),
            customer_name=order_in.customer_name,
            total_amount=total_amount,
            status=OrderStatus.PENDING,
            created_at=datetime.now()
        )
        new_order.order_items = order_items

        for item in order_items:
            db.query(ProductModel).filter(ProductModel.id == item.product_id).update(
                {ProductModel.stock_quantity: ProductModel.stock_quantity - item.quantity}
            )

        db.add(new_order)
        db.commit()
        db.refresh(new_order)
        return new_order

    except Exception:
        db.rollback()
        raise