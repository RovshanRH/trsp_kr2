# Точка входа (Задание 3.1)
from fastapi import FastAPI
from models import UserCreate
from products import router as product_router
from auth import router as auth_router
from headers import router as headers_router

app = FastAPI()


@app.post("/create_user")
def create_user(user: UserCreate):
    return user


app.include_router(product_router)
app.include_router(auth_router)
app.include_router(headers_router)