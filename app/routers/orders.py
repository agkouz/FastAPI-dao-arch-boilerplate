from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.order import OrderCreate, OrderUpdate, OrderResponse
from app.services.order import OrderService
from app.dependencies import get_order_service
from typing import List


router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    user_id: int,
    order_data: OrderCreate,
    order_service: OrderService = Depends(get_order_service)
):
    """
    Create a new order for a user.
    Router responsibility: Handle HTTP, validate input, return response.
    """
    try:
        order = order_service.create_order(user_id, order_data)
        return order
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    order_service: OrderService = Depends(get_order_service)
):
    """Get order by ID"""
    order = order_service.get_order(order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order


@router.get("/", response_model=List[OrderResponse])
def get_orders(
    skip: int = 0,
    limit: int = 100,
    status_filter: str = None,
    order_service: OrderService = Depends(get_order_service)
):
    """
    Get all orders with optional status filter.
    Query params: skip, limit, status_filter
    """
    try:
        if status_filter:
            orders = order_service.get_orders_by_status(status_filter, skip, limit)
        else:
            orders = order_service.get_all_orders(skip, limit)
        return orders
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/user/{user_id}", response_model=List[OrderResponse])
def get_user_orders(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    order_service: OrderService = Depends(get_order_service)
):
    """Get all orders for a specific user"""
    try:
        orders = order_service.get_user_orders(user_id, skip, limit)
        return orders
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order_data: OrderUpdate,
    order_service: OrderService = Depends(get_order_service)
):
    """Update order details"""
    try:
        order = order_service.update_order(order_id, order_data)
        return order
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{order_id}/complete", response_model=OrderResponse)
def complete_order(
    order_id: int,
    order_service: OrderService = Depends(get_order_service)
):
    """Mark order as completed"""
    try:
        order = order_service.complete_order(order_id)
        return order
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: int,
    order_service: OrderService = Depends(get_order_service)
):
    """Cancel an order"""
    try:
        order = order_service.cancel_order(order_id)
        return order
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(
    order_id: int,
    order_service: OrderService = Depends(get_order_service)
):
    """Delete an order (only pending/cancelled orders)"""
    try:
        order_service.delete_order(order_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/user/{user_id}/statistics")
def get_user_statistics(
    user_id: int,
    order_service: OrderService = Depends(get_order_service)
):
    """Get order statistics for a user"""
    try:
        stats = order_service.get_user_statistics(user_id)
        return stats
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
