from typing import Optional

from pydantic import BaseModel, ConfigDict


class CartItem(BaseModel):
    model_config = ConfigDict(extra="ignore")

    ProductId: str
    Amount: int = 1
    Price: Optional[float] = None


class CartItemUpdate(BaseModel):
    ProductId: str
    Amount: int = 1


class CartDisableResponse(BaseModel):
    cartId: int


class DeleteItemQuery(BaseModel):
    amount: int = 1


class OrderFromCart(BaseModel):
    PaymentMethod: Optional[str] = "Credit Card"


class CreateCheckoutSession(BaseModel):
    model_config = ConfigDict(extra="ignore")

    UserEmail: Optional[str] = None
    email: Optional[str] = None
    Amount: Optional[float] = None
    amount: Optional[float] = None
    Currency: Optional[str] = "eur"

    def user_email(self) -> Optional[str]:
        return self.UserEmail or self.email

    def amount_value(self) -> Optional[float]:
        return self.Amount if self.Amount is not None else self.amount


class ConfirmPayment(BaseModel):
    SessionId: Optional[str] = None
    sessionId: Optional[str] = None

    def session_identifier(self) -> Optional[str]:
        return self.SessionId or self.sessionId


class ShipmentCreate(BaseModel):
    OrderId: int
    DestinationAddress: Optional[str] = None
    ShippingAddress: Optional[str] = None
    UserEmail: Optional[str] = None
    Email: Optional[str] = None


class SendMailRequest(BaseModel):
    To: str
    Subject: str
    Body: str


class SendMessageRequest(BaseModel):
    OrderId: int
    PhoneNumber: str
    CustomerName: str