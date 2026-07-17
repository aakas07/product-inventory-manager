from typing import List, Optional

from fastapi import APIRouter, HTTPException, Depends, Query, status
from bson import ObjectId
from bson.errors import InvalidId

from app.database import products_collection
from app.models import ProductCreate, ProductUpdate, ProductOut
from app.auth import get_current_user

router = APIRouter(prefix="/products", tags=["products"])


def serialize(doc: dict) -> dict:
    doc["_id"] = str(doc["_id"])
    return doc


@router.post("/", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
async def create_product(product: ProductCreate, current_user: dict = Depends(get_current_user)):
    existing = await products_collection.find_one({"sku": product.sku})
    if existing:
        raise HTTPException(status_code=400, detail="A product with this SKU already exists")

    result = await products_collection.insert_one(product.model_dump())
    created = await products_collection.find_one({"_id": result.inserted_id})
    return serialize(created)


@router.get("/", response_model=List[ProductOut])
async def list_products(
    category: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None, description="Search by product name"),
    current_user: dict = Depends(get_current_user),
):
    query = {}
    if category:
        query["category"] = category
    if search:
        query["name"] = {"$regex": search, "$options": "i"}

    products = [serialize(doc) async for doc in products_collection.find(query)]
    return products


@router.get("/{product_id}", response_model=ProductOut)
async def get_product(product_id: str, current_user: dict = Depends(get_current_user)):
    doc = await _find_or_404(product_id)
    return serialize(doc)


@router.put("/{product_id}", response_model=ProductOut)
async def update_product(
    product_id: str, updates: ProductUpdate, current_user: dict = Depends(get_current_user)
):
    await _find_or_404(product_id)

    update_data = {k: v for k, v in updates.model_dump().items() if v is not None}
    if update_data:
        await products_collection.update_one({"_id": ObjectId(product_id)}, {"$set": update_data})

    updated = await products_collection.find_one({"_id": ObjectId(product_id)})
    return serialize(updated)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: str, current_user: dict = Depends(get_current_user)):
    await _find_or_404(product_id)
    await products_collection.delete_one({"_id": ObjectId(product_id)})


async def _find_or_404(product_id: str) -> dict:
    try:
        oid = ObjectId(product_id)
    except InvalidId:
        raise HTTPException(status_code=404, detail="Product not found")

    doc = await products_collection.find_one({"_id": oid})
    if doc is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return doc
