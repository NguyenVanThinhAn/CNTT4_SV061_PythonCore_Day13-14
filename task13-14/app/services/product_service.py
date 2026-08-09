from sqlalchemy.orm import Session
from typing import Optional
from app.models.products import ProductModel
from app.models.categories import CategoryModel
from app.schemas.products import ProductCreate, ProductUpdate


def get_products(db: Session, category_id: Optional[int] = None, search: Optional[str] = None):
    query = db.query(ProductModel)
    if category_id is not None:
        query = query.filter(ProductModel.category_id == category_id)
    if search:
        pattern = f"%{search}%"
        query = query.filter(ProductModel.name.ilike(pattern))
    return query.all()


def get_product_by_id(db: Session, product_id: int) -> Optional[ProductModel]:
    return db.query(ProductModel).filter(ProductModel.id == product_id).first()


def get_product_by_code(db: Session, product_code: str) -> Optional[ProductModel]:
    return db.query(ProductModel).filter(ProductModel.product_code == product_code).first()


def create_product(db: Session, product_in: ProductCreate) -> ProductModel:
    if get_product_by_code(db, product_in.product_code):
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mã sản phẩm product_code = '{product_in.product_code}' đã tồn tại trong hệ thống!"
        )

    category = db.query(CategoryModel).filter(CategoryModel.id == product_in.category_id).first()
    if not category:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mã danh mục category_id = {product_in.category_id} không tồn tại trong hệ thống!"
        )

    db_product = ProductModel(**product_in.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def update_product(db: Session, product_id: int, product_in: ProductUpdate) -> Optional[ProductModel]:
    db_product = get_product_by_id(db, product_id)
    if not db_product:
        return None
    update_data = product_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return db_product