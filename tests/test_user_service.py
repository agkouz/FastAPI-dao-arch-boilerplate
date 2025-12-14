import pytest
from unittest.mock import Mock
from app.services.user import UserService
from app.schemas.user import UserCreate, UserUpdate
from app.models.user import User


class TestUserService:
    """Unit tests for UserService - demonstrates testing strategy"""
    
    def test_create_user_success(self):
        """Test successful user creation"""
        # Arrange
        mock_repo = Mock()
        mock_repo.get_by_email.return_value = None  # Email doesn't exist
        mock_repo.create.return_value = User(
            id=1,
            email="test@example.com",
            hashed_password="hashed_pass",
            full_name="Test User"
        )
        
        service = UserService(mock_repo)
        user_data = UserCreate(
            email="test@example.com",
            password="password123",
            full_name="Test User"
        )
        
        # Act
        result = service.create_user(user_data)
        
        # Assert
        assert result.id == 1
        assert result.email == "test@example.com"
        mock_repo.get_by_email.assert_called_once_with("test@example.com")
        mock_repo.create.assert_called_once()
    
    def test_create_user_duplicate_email(self):
        """Test user creation with duplicate email - should raise ValueError"""
        # Arrange
        mock_repo = Mock()
        mock_repo.get_by_email.return_value = User(
            id=1, 
            email="exists@example.com", 
            hashed_password="hash"
        )
        
        service = UserService(mock_repo)
        user_data = UserCreate(
            email="exists@example.com",
            password="password123"
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="Email already registered"):
            service.create_user(user_data)
        
        mock_repo.get_by_email.assert_called_once_with("exists@example.com")
        mock_repo.create.assert_not_called()
    
    def test_update_user_success(self):
        """Test successful user update"""
        # Arrange
        existing_user = User(
            id=1,
            email="old@example.com",
            hashed_password="hash",
            full_name="Old Name"
        )
        
        mock_repo = Mock()
        mock_repo.get_by_id.return_value = existing_user
        mock_repo.get_by_email.return_value = None
        mock_repo.update.return_value = existing_user
        
        service = UserService(mock_repo)
        update_data = UserUpdate(
            email="new@example.com",
            full_name="New Name"
        )
        
        # Act
        result = service.update_user(1, update_data)
        
        # Assert
        assert result.email == "new@example.com"
        assert result.full_name == "New Name"
        mock_repo.update.assert_called_once()
    
    def test_update_user_not_found(self):
        """Test updating non-existent user"""
        # Arrange
        mock_repo = Mock()
        mock_repo.get_by_id.return_value = None
        
        service = UserService(mock_repo)
        update_data = UserUpdate(full_name="New Name")
        
        # Act & Assert
        with pytest.raises(ValueError, match="User not found"):
            service.update_user(999, update_data)
    
    def test_authenticate_user_success(self):
        """Test successful authentication"""
        # Arrange
        user = User(
            id=1,
            email="test@example.com",
            hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzpLaEZPCq"  # "password"
        )
        
        mock_repo = Mock()
        mock_repo.get_by_email.return_value = user
        
        service = UserService(mock_repo)
        
        # Act
        result = service.authenticate_user("test@example.com", "password")
        
        # Assert
        assert result is not None
        assert result.email == "test@example.com"
    
    def test_authenticate_user_wrong_password(self):
        """Test authentication with wrong password"""
        # Arrange
        user = User(
            id=1,
            email="test@example.com",
            hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzpLaEZPCq"
        )
        
        mock_repo = Mock()
        mock_repo.get_by_email.return_value = user
        
        service = UserService(mock_repo)
        
        # Act
        result = service.authenticate_user("test@example.com", "wrongpassword")
        
        # Assert
        assert result is None
