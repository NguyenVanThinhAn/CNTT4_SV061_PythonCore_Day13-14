from fastapi import FastAPI
from app.database import engine, Base
from app.routers import products, orders, categories

app = FastAPI(title="Ecommerce Management API")

Base.metadata.create_all(bind=engine)

app.include_router(products.router)
app.include_router(orders.router)
app.include_router(categories.router)