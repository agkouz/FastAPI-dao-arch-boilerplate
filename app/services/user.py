from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.models.user import User
from typing import Optional
from passlib.context import CryptContext


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    """Service layer - contains ALL business logic for users"""
    
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo
    
    def get_user(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.user_repo.get_by_id(user_id)
    
    def get_all_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        """Get all users with pagination"""
        return self.user_repo.get_all(skip, limit)
    
    def create_user(self, user_data: UserCreate) -> User:
        """
        Create new user - contains business logic:
        1. Check if email already exists
        2. Hash password
        3. Create user
        """
        # Business rule: Email must be unique
        existing_user = self.user_repo.get_by_email(user_data.email)
        if existing_user:
            raise ValueError("Email already registered")
        
        # Business logic: Hash password before storing
        hashed_password = pwd_context.hash(user_data.password)
        
        # Create user via repository
        return self.user_repo.create(
            email=user_data.email,
            hashed_password=hashed_password,
            full_name=user_data.full_name
        )
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> User:
        """
        Update user - contains business logic:
        1. Check user exists
        2. Validate email uniqueness if changed
        3. Hash password if provided
        4. Update user
        """
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        # Business rule: If email is being changed, check uniqueness
        if user_data.email and user_data.email != user.email:
            existing_user = self.user_repo.get_by_email(user_data.email)
            if existing_user:
                raise ValueError("Email already in use")
            user.email = user_data.email
        
        # Update full name if provided
        if user_data.full_name is not None:
            user.full_name = user_data.full_name
        
        # Business logic: Hash new password if provided
        if user_data.password:
            user.hashed_password = pwd_context.hash(user_data.password)
        
        return self.user_repo.update(user)
    
    def delete_user(self, user_id: int) -> None:
        """Delete user"""
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        self.user_repo.delete(user)
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Authenticate user - business logic for login
        """
        user = self.user_repo.get_by_email(email)
        if not user:
            return None
        
        if not pwd_context.verify(password, user.hashed_password):
            return None
        
        return user
