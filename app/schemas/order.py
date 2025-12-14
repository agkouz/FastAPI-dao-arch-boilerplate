from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class OrderCreate(BaseModel):
    """Schema for creating a new order"""
    product_name: str = Field(..., min_length=1, max_length=200)
    quantity: int = Field(..., gt=0)
    unit_price: float = Field(..., gt=0)


class OrderUpdate(BaseModel):
    """Schema for updating order"""
    product_name: Optional[str] = Field(None, min_length=1, max_length=200)
    quantity: Optional[int] = Field(None, gt=0)
    unit_price: Optional[float] = Field(None, gt=0)
    status: Optional[str] = Field(None, pattern="^(pending|completed|cancelled)$")


class OrderResponse(BaseModel):
    """Schema for API responses"""
    id: int
    user_id: int
    product_name: str
    quantity: int
    unit_price: float
    total_amount: float
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OrderWithUser(BaseModel):
    """Schema for order with user details"""
    id: int
    product_name: str
    quantity: int
    unit_price: float
    total_amount: float
    status: str
    created_at: datetime
    user_email: str
    user_name: Optional[str]

    class Config:
        from_attributes = True
