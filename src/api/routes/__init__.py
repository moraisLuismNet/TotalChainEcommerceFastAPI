from fastapi import APIRouter

from src.api.routes import (
    audit_logs_routes,
    auth_routes,
    cart_details_routes,
    carts_routes,
    categories_routes,
    images_routes,
    kardex_routes,
    mails_routes,
    messages_routes,
    orders_routes,
    payment_routes,
    products_routes,
    references_routes,
    shipments_routes,
    stocks_routes,
    sub_categories_routes,
    users_routes,
)

api_router = APIRouter()

api_router.include_router(auth_routes.router)
api_router.include_router(users_routes.router)
api_router.include_router(categories_routes.router)
api_router.include_router(sub_categories_routes.router)
api_router.include_router(references_routes.router)
api_router.include_router(products_routes.router)
api_router.include_router(carts_routes.router)
api_router.include_router(cart_details_routes.router)
api_router.include_router(orders_routes.router)
api_router.include_router(payment_routes.router)
api_router.include_router(shipments_routes.router)
api_router.include_router(kardex_routes.router)
api_router.include_router(stocks_routes.router)
api_router.include_router(audit_logs_routes.router)
api_router.include_router(mails_routes.router)
api_router.include_router(messages_routes.router)
api_router.include_router(images_routes.router)