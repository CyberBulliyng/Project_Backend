#app/api/v1/orders.py
from fastapi import APIRouter, Depends, HTTPException, Request,Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.order_service import OrderService
from app.schemas.order import OrderRead, OrderStatusUpdate
from app.core.security import get_current_user
from app.models.user import User
from app.core.rate_limiter import limiter

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/")
@limiter.limit("5/minute")
async def create_order(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    idempotency_key: str | None = Header(None, alias="Idempotency-Key")
):
    service = OrderService()
    try:
        result = await service.create_from_cart(db, current_user.id, idempotency_key)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# @router.get("/", response_model=list[OrderRead])
# async def get_my_orders(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
#     if not current_user:
#         return []
#     service = OrderService()
#     return await service.get_user_orders(db, current_user.id)

# @router.patch("/{order_id}/status")
# async def update_order_status(
#     order_id: int,
#     status_update: OrderStatusUpdate,
#     db: AsyncSession = Depends(get_db),
#     current_user: User = Depends(get_current_user)
# ):
#     if not current_user:
#         raise HTTPException(status_code=401, detail="Не авторизован")
#     service = OrderService()
#     await service.change_status(db, order_id, status_update.status, current_user)
#     return {"message": "Статус заказа обновлён"}