from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.repositories.user import UserRepository
from app.repositories.order import OrderRepository
from app.services.user import UserService
from app.services.order import OrderService


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    """Dependency for UserRepository"""
    return UserRepository(db)


def get_order_repository(db: Session = Depends(get_db)) -> OrderRepository:
    """Dependency for OrderRepository"""
    return OrderRepository(db)


def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository)
) -> UserService:
    """Dependency for UserService"""
    return UserService(user_repo)


def get_order_service(
    order_repo: OrderRepository = Depends(get_order_repository),
    user_repo: UserRepository = Depends(get_user_repository)
) -> OrderService:
    """Dependency for OrderService - needs both repositories"""
    return OrderService(order_repo, user_repo)
