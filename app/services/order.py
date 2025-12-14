from app.repositories.order import OrderRepository
from app.repositories.user import UserRepository
from app.schemas.order import OrderCreate, OrderUpdate
from app.models.order import Order
from typing import List, Optional


class OrderService:
    """Service layer - contains ALL business logic for orders"""
    
    def __init__(self, order_repo: OrderRepository, user_repo: UserRepository):
        self.order_repo = order_repo
        self.user_repo = user_repo
    
    def get_order(self, order_id: int) -> Optional[Order]:
        """Get order by ID"""
        return self.order_repo.get_by_id(order_id)
    
    def get_all_orders(self, skip: int = 0, limit: int = 100) -> List[Order]:
        """Get all orders with pagination"""
        return self.order_repo.get_all(skip, limit)
    
    def get_user_orders(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Order]:
        """
        Get all orders for a specific user
        Business rule: User must exist
        """
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        return self.order_repo.get_by_user(user_id, skip, limit)
    
    def get_orders_by_status(self, status: str, skip: int = 0, limit: int = 100) -> List[Order]:
        """Get orders by status"""
        valid_statuses = ["pending", "completed", "cancelled"]
        if status not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        
        return self.order_repo.get_by_status(status, skip, limit)
    
    def create_order(self, user_id: int, order_data: OrderCreate) -> Order:
        """
        Create new order - contains business logic:
        1. Validate user exists and is active
        2. Calculate total amount
        3. Apply business rules (minimum order, max quantity, etc.)
        4. Create order
        """
        # Business rule: User must exist and be active
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        if not user.is_active:
            raise ValueError("User account is not active")
        
        # Business rule: Maximum quantity per order is 1000
        if order_data.quantity > 1000:
            raise ValueError("Quantity cannot exceed 1000 units per order")
        
        # Business logic: Calculate total amount
        total_amount = order_data.quantity * order_data.unit_price
        
        # Business rule: Minimum order value is $1
        if total_amount < 1.0:
            raise ValueError("Order total must be at least $1.00")
        
        # Create order via repository
        return self.order_repo.create(
            user_id=user_id,
            product_name=order_data.product_name,
            quantity=order_data.quantity,
            unit_price=order_data.unit_price,
            total_amount=total_amount
        )
    
    def update_order(self, order_id: int, order_data: OrderUpdate) -> Order:
        """
        Update order - contains business logic:
        1. Check order exists
        2. Validate status transitions
        3. Recalculate total if quantity/price changed
        4. Update order
        """
        order = self.order_repo.get_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        # Business rule: Cannot update completed or cancelled orders
        if order.status in ["completed", "cancelled"]:
            raise ValueError(f"Cannot update {order.status} orders")
        
        # Update fields if provided
        if order_data.product_name is not None:
            order.product_name = order_data.product_name
        
        if order_data.quantity is not None:
            if order_data.quantity > 1000:
                raise ValueError("Quantity cannot exceed 1000 units per order")
            order.quantity = order_data.quantity
        
        if order_data.unit_price is not None:
            order.unit_price = order_data.unit_price
        
        # Recalculate total if quantity or price changed
        if order_data.quantity is not None or order_data.unit_price is not None:
            order.total_amount = order.quantity * order.unit_price
            
            if order.total_amount < 1.0:
                raise ValueError("Order total must be at least $1.00")
        
        # Update status with validation
        if order_data.status is not None:
            # Business rule: Status transition validation
            valid_transitions = {
                "pending": ["completed", "cancelled"],
                "completed": [],
                "cancelled": []
            }
            
            if order_data.status not in valid_transitions.get(order.status, []):
                raise ValueError(
                    f"Invalid status transition from {order.status} to {order_data.status}"
                )
            
            order.status = order_data.status
        
        return self.order_repo.update(order)
    
    def cancel_order(self, order_id: int) -> Order:
        """
        Cancel order - business logic for cancellation
        """
        order = self.order_repo.get_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        # Business rule: Cannot cancel completed orders
        if order.status == "completed":
            raise ValueError("Cannot cancel completed orders")
        
        if order.status == "cancelled":
            raise ValueError("Order is already cancelled")
        
        order.status = "cancelled"
        return self.order_repo.update(order)
    
    def complete_order(self, order_id: int) -> Order:
        """
        Complete order - business logic for completion
        """
        order = self.order_repo.get_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        if order.status != "pending":
            raise ValueError("Only pending orders can be completed")
        
        order.status = "completed"
        return self.order_repo.update(order)
    
    def delete_order(self, order_id: int) -> None:
        """
        Delete order - business rule validation
        """
        order = self.order_repo.get_by_id(order_id)
        if not order:
            raise ValueError("Order not found")
        
        # Business rule: Cannot delete completed orders
        if order.status == "completed":
            raise ValueError("Cannot delete completed orders")
        
        self.order_repo.delete(order)
    
    def get_user_statistics(self, user_id: int) -> dict:
        """
        Get user order statistics - business logic aggregation
        """
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        total_orders = self.order_repo.count_by_user(user_id)
        total_spent = self.order_repo.get_user_total_spent(user_id)
        
        return {
            "user_id": user_id,
            "user_email": user.email,
            "total_orders": total_orders,
            "total_spent": total_spent,
            "average_order_value": total_spent / total_orders if total_orders > 0 else 0
        }
