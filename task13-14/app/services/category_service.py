from sqlalchemy.orm import Session
from typing import Optional
from app.models.categories import CategoryModel
from app.models.products import ProductModel


def get_all_categories(db: Session):
    return db.query(CategoryModel).all()


def get_category_by_id(db: Session, category_id: int) -> Optional[CategoryModel]:
    return db.query(CategoryModel).filter(CategoryModel.id == category_id).first()


def create_category(db: Session, name: str, description: Optional[str] = None) -> CategoryModel:
    db_cat = CategoryModel(name=name, description=description)
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat


def delete_category(db: Session, category_id: int) -> bool:
    db_cat = get_category_by_id(db, category_id)
    if not db_cat:
        return False

    products_count = db.query(ProductModel).filter(ProductModel.category_id == category_id).count()
    if products_count > 0:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Danh mục ID {category_id} đang chứa {products_count} sản phẩm, không thể xóa!"
        )

    db.delete(db_cat)
    db.commit()
    return True