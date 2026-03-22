# Задание 3.2
from fastapi import APIRouter, Query

router = APIRouter()

sample_product_1 = {
    "product_id": 123,
    "name": "Smartphone",
    "category": "Electronics",
    "price": 599.99
}

sample_product_2 = {
    "product_id": 456,
    "name": "Phone Case",
    "category": "Accessories",
    "price": 19.99
}

sample_product_3 = {
    "product_id": 789,
    "name": "Iphone",
    "category": "Electronics",
    "price": 1299.99
}

sample_product_4 = {
    "product_id": 101,
    "name": "Headphones",
    "category": "Accessories",
    "price": 99.99
}

sample_product_5 = {
    "product_id": 202,
    "name": "Smartwatch",
    "category": "Electronics",
    "price": 299.99
}

sample_products = [
    sample_product_1,
    sample_product_2,
    sample_product_3,
    sample_product_4,
    sample_product_5
]


@router.get("/product/{product_id}")
def get_product(product_id: int):
    for product in sample_products:
        if product["product_id"] == product_id:
            return product
    return {"message": "Product not found"}


@router.get("/products/search")
def search_products(
        keyword: str,
        category: str | None = None,
        limit: int = Query(default=10)
):
    result = []

    for product in sample_products:
        if keyword.lower() in product["name"].lower():
            if category:
                if product["category"].lower() == category.lower():
                    result.append(product)
            else:
                result.append(product)

    return result[:limit]