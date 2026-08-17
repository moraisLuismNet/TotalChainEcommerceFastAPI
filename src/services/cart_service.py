import logging
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config.settings import settings
from src.domain.models import CartDetail
from src.domain.repositories.cart_repository import CartRepository
from src.services.audit_log_service import AuditLogService
from src.services.product_service import ProductService

logger = logging.getLogger(__name__)


class CartService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = CartRepository(db)
        self.product_service = ProductService(db)
        self.audit_service = AuditLogService(db)

    def _normalize(self, email: str) -> str:
        return (email or "").strip().lower()

    async def create_cart(self, user_email: str, enabled: bool = True) -> Any:
        email = self._normalize(user_email)
        existing = await self.repository.get_active_cart(email)
        if existing:
            return existing
        cart = await self.repository.create(
            {"UserEmail": email, "TotalPrice": 0, "Enabled": enabled}
        )
        await self.db.flush()
        return cart

    async def has_active_cart(self, user_email: str) -> bool:
        cart = await self.repository.get_active_cart(self._normalize(user_email))
        return cart is not None

    async def get_cart_status(self, user_email: str) -> Optional[dict]:
        cart = await self.repository.get_by_user_email(self._normalize(user_email))
        if cart is None:
            return None
        return {"Enabled": cart.Enabled}

    async def get_cart_by_email(self, user_email: str) -> Optional[Any]:
        return await self.repository.get_cart_by_email_with_details(self._normalize(user_email))

    async def get_active_cart_by_email(self, user_email: str) -> Optional[Any]:
        return await self.repository.get_active_cart_with_details(self._normalize(user_email))

    async def get_cart_by_id(self, cart_id: int) -> Optional[Any]:
        return await self.repository.get_cart_with_details(cart_id)

    async def get_all_carts(self) -> list:
        carts = await self.repository.get_all()
        result = []
        for cart in carts:
            loaded = await self.repository.get_cart_with_details(cart.IdCart)
            result.append(loaded if loaded is not None else cart)
        return result

    async def get_cart_count(self, user_email: str) -> int:
        cart = await self.repository.get_active_cart(self._normalize(user_email))
        if cart is None:
            return 0
        return await self.repository.count_active_items(cart.IdCart)

    async def add_item_to_cart(self, user_email: str, item: dict) -> Any:
        email = self._normalize(user_email)
        cart = await self.repository.get_active_cart(email)
        if cart is None:
            disabled = await self.repository.get_disabled_cart(email)
            if disabled is not None:
                disabled.Enabled = True
                cart = disabled
            else:
                cart = await self.repository.create(
                    {"UserEmail": email, "TotalPrice": 0, "Enabled": True}
                )
        await self.db.flush()

        product = await self.product_service.get_plain_by_id(item["ProductId"])
        if product is None:
            raise ValueError("Product not found")

        existing = await self.repository.detail_by_cart_and_product(cart.IdCart, item["ProductId"])
        added_amount = int(item.get("Amount", 1))
        if existing is not None:
            existing.Amount = existing.Amount + added_amount
            existing.Price = product.UnitPrice
        else:
            self.db.add(
                CartDetail(
                    CartId=cart.IdCart,
                    ProductId=item["ProductId"],
                    Amount=added_amount,
                    Price=product.UnitPrice,
                )
            )
        await self.db.flush()
        await self.update_cart_total_price(cart.IdCart)

        try:
            await self.check_low_stock(product)
        except Exception as error:
            logger.error("Low stock check failed: %s", error)

        return await self.get_cart_by_id(cart.IdCart)

    async def update_cart_total_price(self, cart_id: int) -> None:
        cart = await self.db.get(self.repository.model, cart_id)
        if cart is None:
            return
        details = await self.repository.details_by_cart(cart_id)
        total = sum(float(detail.Price or 0) * detail.Amount for detail in details)
        cart.TotalPrice = round(total, 2)
        await self.db.flush()

    async def update_item_in_cart(self, user_email: str, item: dict) -> Optional[Any]:
        email = self._normalize(user_email)
        cart = await self.repository.get_active_cart(email)
        if cart is None:
            raise ValueError("No active cart found")
        detail = await self.repository.detail_by_cart_and_product(cart.IdCart, item["ProductId"])
        if detail is None:
            raise ValueError("Product not found in cart")
        product = await self.product_service.get_plain_by_id(item["ProductId"])
        if product is None:
            raise ValueError("Product not found")
        new_amount = int(item.get("Amount", 1))
        detail.Amount = new_amount
        detail.Price = product.UnitPrice
        await self.db.flush()
        await self.update_cart_total_price(cart.IdCart)
        return await self.get_cart_by_id(cart.IdCart)

    async def remove_item_from_cart(self, user_email: str, product_id: str, amount: int = 1) -> Optional[Any]:
        email = self._normalize(user_email)
        cart = await self.repository.get_active_cart(email)
        if cart is None:
            return None
        detail = await self.repository.detail_by_cart_and_product(cart.IdCart, product_id)
        if detail is None:
            return None
        product = await self.product_service.get_plain_by_id(product_id)
        if product is None:
            return None
        if detail.Amount <= amount:
            await self.db.delete(detail)
        else:
            detail.Amount = detail.Amount - amount
        await self.db.flush()
        await self.update_cart_total_price(cart.IdCart)
        return await self.get_cart_by_id(cart.IdCart)

    async def clear_cart(self, user_email: str) -> Optional[Any]:
        email = self._normalize(user_email)
        cart = await self.repository.get_active_cart(email)
        if cart is None:
            return None
        await self.repository.delete_details(cart.IdCart)
        cart.TotalPrice = 0
        await self.db.flush()
        return await self.get_cart_by_id(cart.IdCart)

    async def disable_cart(self, user_email: str) -> Optional[int]:
        email = self._normalize(user_email)
        cart = await self.repository.get_active_cart(email)
        if cart is None:
            return None
        if cart.Enabled:
            cart.Enabled = False
            await self.db.flush()
        return cart.IdCart

    async def enable_cart(self, user_email: str) -> Optional[Any]:
        email = self._normalize(user_email)
        cart = await self.repository.get_disabled_cart(email)
        if cart is None:
            raise ValueError("No disabled cart found for this user")
        cart.Enabled = True
        await self.db.flush()
        return await self.get_cart_by_id(cart.IdCart)

    async def check_low_stock(self, product: Any) -> None:
        available = await self.product_service.repository.get_available_stock(product.Id)
        min_stock = product.MinStock if product.MinStock is not None else 5
        if available <= min_stock:
            subject = f"Low Stock Alert: {product.Name}"
            body = (
                f"<h2>Low Stock Alert</h2>"
                f"<p>Product <b>{product.Name}</b> (ID: {product.Id}) is running low.</p>"
                f"<p>Current available stock: <b>{available}</b></p>"
                f"<p>Minimum stock threshold: <b>{min_stock}</b></p>"
            )
            from src.services.email_service import EmailService

            try:
                await EmailService(self.db).send_email_async(
                    settings.EMAIL_ADMIN_EMAIL, subject, body, "LowStock", None
                )
            except Exception as error:
                logger.error("Low stock email failed: %s", error)