"""Données échangées avec la boutique (les noms de champs sont ceux du frontend)."""
from datetime import datetime
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Email = Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, max_length=200,
                                         pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]


class Error(BaseModel):
    detail: str


class Category(BaseModel):
    id: str
    name: str


class Product(BaseModel):
    id: str
    name: str
    category: str
    price: float
    rating: float
    stock: int
    emoji: str
    description: str


class Login(BaseModel):
    email: Email
    password: str = Field(min_length=1, max_length=128)


class Register(BaseModel):
    name: Text
    email: Email
    password: str = Field(min_length=6, max_length=128)


class User(BaseModel):
    id: str
    name: str
    email: str


class Session(BaseModel):
    user: User
    token: str


class OrderLine(BaseModel):
    productId: str = Field(min_length=1, max_length=64)
    quantity: int = Field(ge=1, le=1000)
    # envoyés par la boutique mais ignorés : le serveur relit nom et prix en base
    name: Optional[str] = None
    price: Optional[float] = None


class Shipping(BaseModel):
    fullName: Text
    address: Text
    city: Text
    postalCode: Text


class OrderIn(BaseModel):
    userId: Optional[str] = None  # ignoré : l'utilisateur vient du jeton
    items: list[OrderLine] = Field(min_length=1, max_length=100)
    shipping: Shipping


class OrderItem(BaseModel):
    productId: str
    name: str
    price: float
    quantity: int


class Order(BaseModel):
    id: str
    userId: str
    items: list[OrderItem]
    shipping: Shipping
    total: float
    status: str
    createdAt: datetime


class Event(BaseModel):
    """Schéma T05 (docs/schemas/event.schema.json)."""
    model_config = ConfigDict(extra="forbid")
    event_type: Literal["view", "add_to_cart", "purchase"]
    user_id: Optional[str] = None
    session_id: str = Field(min_length=1, max_length=100)
    product_id: str = Field(min_length=1, max_length=100)
    quantity: int = Field(ge=1)
    price: float = Field(gt=0, allow_inf_nan=False)
    order_id: Optional[str] = None
    timestamp: datetime

    @model_validator(mode="after")
    def purchase_has_order(self):
        if self.event_type == "purchase" and not self.order_id:
            raise ValueError("order_id obligatoire pour purchase")
        return self
