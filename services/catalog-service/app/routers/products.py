from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import require_seller_id
from app.models import Category, Product
from app.schemas import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(prefix="/v1/products", tags=["products"])


async def _get_owned_product(
    session: AsyncSession, product_id: UUID, seller_id: UUID
) -> Product:
    product = await session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    if product.seller_id != seller_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only modify your own products",
        )
    return product


@router.get("", response_model=list[ProductRead])
async def list_products(
    session: AsyncSession = Depends(get_session),
    category_id: UUID | None = Query(default=None),
    seller_id: UUID | None = Query(default=None),
    q: str | None = Query(default=None, description="Full-text-ish search by title/description"),
    only_active: bool = Query(default=True),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[Product]:
    stmt = select(Product)
    if category_id is not None:
        stmt = stmt.where(Product.category_id == category_id)
    if seller_id is not None:
        stmt = stmt.where(Product.seller_id == seller_id)
    if only_active:
        stmt = stmt.where(Product.is_active.is_(True))
    if q:
        like = f"%{q.lower()}%"
        stmt = stmt.where(
            or_(
                Product.title.ilike(like),
                Product.description.ilike(like),
            )
        )
    stmt = stmt.order_by(Product.created_at.desc()).limit(limit).offset(offset)
    result = await session.execute(stmt)
    return list(result.scalars().all())


@router.get("/{product_id}", response_model=ProductRead)
async def get_product(
    product_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> Product:
    product = await session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreate,
    session: AsyncSession = Depends(get_session),
    seller_id: UUID = Depends(require_seller_id),
) -> Product:
    category = await session.get(Category, payload.category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown category_id")

    product = Product(
        seller_id=seller_id,
        category_id=payload.category_id,
        sku=payload.sku,
        title=payload.title,
        description=payload.description,
        price=payload.price,
        currency=payload.currency,
        stock=payload.stock,
    )
    session.add(product)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product with this SKU already exists",
        ) from exc
    await session.refresh(product)
    return product


@router.patch("/{product_id}", response_model=ProductRead)
async def update_product(
    product_id: UUID,
    payload: ProductUpdate,
    session: AsyncSession = Depends(get_session),
    seller_id: UUID = Depends(require_seller_id),
) -> Product:
    product = await _get_owned_product(session, product_id, seller_id)

    data = payload.model_dump(exclude_unset=True)

    if "category_id" in data:
        category = await session.get(Category, data["category_id"])
        if category is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unknown category_id")

    for field, value in data.items():
        setattr(product, field, value)

    await session.commit()
    await session.refresh(product)
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deactivate_product(
    product_id: UUID,
    session: AsyncSession = Depends(get_session),
    seller_id: UUID = Depends(require_seller_id),
) -> None:
    product = await _get_owned_product(session, product_id, seller_id)
    product.is_active = False
    await session.commit()
