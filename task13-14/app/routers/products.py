from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.services import product_service
from app.schemas.products import ProductCreate, ProductUpdate, ProductResponse

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("/", response_model=List[ProductResponse])
def get_products(
    category_id: Optional[int] = Query(None, description="Lọc theo ID danh mục"),
    search: Optional[str] = Query(None, description="Tìm kiếm theo tên sản phẩm"),
    db: Session = Depends(get_db)
):
    products = product_service.get_products(db, category_id=category_id, search=search)
    result = []
    for p in products:
        resp = ProductResponse.model_validate(p)
        if p.category:
            resp.category_name = p.category.name
        result.append(resp)
    return result


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product_in: ProductCreate, db: Session = Depends(get_db)):
    db_product = product_service.create_product(db, product_in)
    resp = ProductResponse.model_validate(db_product)
    if db_product.category:
        resp.category_name = db_product.category.name
    return resp


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_in: ProductUpdate,
    db: Session = Depends(get_db)
):
    db_product = product_service.update_product(db, product_id, product_in)
    if not db_product:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Sản phẩm ID {product_id} không tồn tại trong hệ thống")
    resp = ProductResponse.model_validate(db_product)
    if db_product.category:
        resp.category_name = db_product.category.name
    return resp