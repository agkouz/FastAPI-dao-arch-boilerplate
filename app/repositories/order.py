from sqlalchemy.orm import Session, joinedload
from app.models.order import Order
from typing import Optional, List


class OrderRepository:
    """Repository layer - handles ALL database operations for Order"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, order_id: int) -> Optional[Order]:
        """Get order by ID with user relationship loaded"""
        return self.db.query(Order).options(joinedload(Order.user)).filter(Order.id == order_id).first()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Order]:
        """Get all orders with pagination"""
        return self.db.query(Order).options(joinedload(Order.user)).offset(skip).limit(limit).all()
    
    def get_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Order]:
        """Get all orders for a specific user"""
        return (
            self.db.query(Order)
            .filter(Order.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_status(self, status: str, skip: int = 0, limit: int = 100) -> List[Order]:
        """Get orders by status"""
        return (
            self.db.query(Order)
            .options(joinedload(Order.user))
            .filter(Order.status == status)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def create(
        self,
        user_id: int,
        product_name: str,
        quantity: int,
        unit_price: float,
        total_amount: float
    ) -> Order:
        """Create new order"""
        order = Order(
            user_id=user_id,
            product_name=product_name,
            quantity=quantity,
            unit_price=unit_price,
            total_amount=total_amount,
            status="pending"
        )
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return order
    
    def update(self, order: Order) -> Order:
        """Update existing order"""
        self.db.commit()
        self.db.refresh(order)
        return order
    
    def delete(self, order: Order) -> None:
        """Delete order"""
        self.db.delete(order)
        self.db.commit()
    
    def count_by_user(self, user_id: int) -> int:
        """Count orders for a user"""
        return self.db.query(Order).filter(Order.user_id == user_id).count()
    
    def get_user_total_spent(self, user_id: int) -> float:
        """Calculate total amount spent by user"""
        from sqlalchemy import func
        result = (
            self.db.query(func.sum(Order.total_amount))
            .filter(Order.user_id == user_id, Order.status == "completed")
            .scalar()
        )
        return result or 0.0
