from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.services import order_service
from app.schemas.orders import OrderCreate, OrderResponse, OrderItemResponse

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(order_in: OrderCreate, db: Session = Depends(get_db)):
    db_order = order_service.create_order(db, order_in)
    return _build_order_response(db_order)


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):
    db_order = order_service.get_order_by_id(db, order_id)
    if not db_order:
        raise HTTPException(status_code=404, detail=f"Đơn hàng ID {order_id} không tồn tại trong hệ thống")
    return _build_order_response(db_order)


def _build_order_response(db_order) -> OrderResponse:
    items = []
    for item in db_order.order_items:
        resp_item = OrderItemResponse(
            id=item.id,
            product_id=item.product_id,
            product_name=item.product.name if item.product else None,
            quantity=item.quantity,
            unit_price=item.unit_price
        )
        items.append(resp_item)

    return OrderResponse(
        id=db_order.id,
        order_code=db_order.order_code,
        customer_name=db_order.customer_name,
        total_amount=db_order.total_amount,
        status=db_order.status,
        created_at=db_order.created_at.isoformat() if db_order.created_at else None,
        items=items
    )