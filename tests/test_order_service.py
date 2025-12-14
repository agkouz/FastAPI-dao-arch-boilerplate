import pytest
from unittest.mock import Mock
from app.services.order import OrderService
from app.schemas.order import OrderCreate, OrderUpdate
from app.models.order import Order
from app.models.user import User


class TestOrderService:
    """Unit tests for OrderService"""
    
    def test_create_order_success(self):
        """Test successful order creation"""
        # Arrange
        user = User(id=1, email="test@example.com", is_active=1)
        
        mock_order_repo = Mock()
        mock_user_repo = Mock()
        mock_user_repo.get_by_id.return_value = user
        mock_order_repo.create.return_value = Order(
            id=1,
            user_id=1,
            product_name="Test Product",
            quantity=5,
            unit_price=10.0,
            total_amount=50.0,
            status="pending"
        )
        
        service = OrderService(mock_order_repo, mock_user_repo)
        order_data = OrderCreate(
            product_name="Test Product",
            quantity=5,
            unit_price=10.0
        )
        
        # Act
        result = service.create_order(1, order_data)
        
        # Assert
        assert result.id == 1
        assert result.total_amount == 50.0
        mock_order_repo.create.assert_called_once()
    
    def test_create_order_user_not_found(self):
        """Test order creation with non-existent user"""
        # Arrange
        mock_order_repo = Mock()
        mock_user_repo = Mock()
        mock_user_repo.get_by_id.return_value = None
        
        service = OrderService(mock_order_repo, mock_user_repo)
        order_data = OrderCreate(
            product_name="Test Product",
            quantity=5,
            unit_price=10.0
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="User not found"):
            service.create_order(999, order_data)
    
    def test_create_order_inactive_user(self):
        """Test order creation for inactive user"""
        # Arrange
        user = User(id=1, email="test@example.com", is_active=0)
        
        mock_order_repo = Mock()
        mock_user_repo = Mock()
        mock_user_repo.get_by_id.return_value = user
        
        service = OrderService(mock_order_repo, mock_user_repo)
        order_data = OrderCreate(
            product_name="Test Product",
            quantity=5,
            unit_price=10.0
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="User account is not active"):
            service.create_order(1, order_data)
    
    def test_create_order_exceeds_max_quantity(self):
        """Test order creation exceeding max quantity"""
        # Arrange
        user = User(id=1, email="test@example.com", is_active=1)
        
        mock_order_repo = Mock()
        mock_user_repo = Mock()
        mock_user_repo.get_by_id.return_value = user
        
        service = OrderService(mock_order_repo, mock_user_repo)
        order_data = OrderCreate(
            product_name="Test Product",
            quantity=1001,  # Exceeds max of 1000
            unit_price=10.0
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="Quantity cannot exceed 1000"):
            service.create_order(1, order_data)
    
    def test_create_order_below_minimum_value(self):
        """Test order creation below minimum value"""
        # Arrange
        user = User(id=1, email="test@example.com", is_active=1)
        
        mock_order_repo = Mock()
        mock_user_repo = Mock()
        mock_user_repo.get_by_id.return_value = user
        
        service = OrderService(mock_order_repo, mock_user_repo)
        order_data = OrderCreate(
            product_name="Test Product",
            quantity=1,
            unit_price=0.50  # Total = $0.50, below $1.00 minimum
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="Order total must be at least"):
            service.create_order(1, order_data)
    
    def test_cancel_order_success(self):
        """Test successful order cancellation"""
        # Arrange
        order = Order(
            id=1,
            user_id=1,
            product_name="Test",
            quantity=5,
            unit_price=10.0,
            total_amount=50.0,
            status="pending"
        )
        
        mock_order_repo = Mock()
        mock_order_repo.get_by_id.return_value = order
        mock_order_repo.update.return_value = order
        mock_user_repo = Mock()
        
        service = OrderService(mock_order_repo, mock_user_repo)
        
        # Act
        result = service.cancel_order(1)
        
        # Assert
        assert result.status == "cancelled"
        mock_order_repo.update.assert_called_once()
    
    def test_cancel_completed_order(self):
        """Test cancelling a completed order - should fail"""
        # Arrange
        order = Order(
            id=1,
            user_id=1,
            product_name="Test",
            quantity=5,
            unit_price=10.0,
            total_amount=50.0,
            status="completed"
        )
        
        mock_order_repo = Mock()
        mock_order_repo.get_by_id.return_value = order
        mock_user_repo = Mock()
        
        service = OrderService(mock_order_repo, mock_user_repo)
        
        # Act & Assert
        with pytest.raises(ValueError, match="Cannot cancel completed orders"):
            service.cancel_order(1)
    
    def test_complete_order_success(self):
        """Test successful order completion"""
        # Arrange
        order = Order(
            id=1,
            user_id=1,
            product_name="Test",
            quantity=5,
            unit_price=10.0,
            total_amount=50.0,
            status="pending"
        )
        
        mock_order_repo = Mock()
        mock_order_repo.get_by_id.return_value = order
        mock_order_repo.update.return_value = order
        mock_user_repo = Mock()
        
        service = OrderService(mock_order_repo, mock_user_repo)
        
        # Act
        result = service.complete_order(1)
        
        # Assert
        assert result.status == "completed"
    
    def test_get_user_statistics(self):
        """Test getting user order statistics"""
        # Arrange
        user = User(id=1, email="test@example.com", is_active=1)
        
        mock_order_repo = Mock()
        mock_order_repo.count_by_user.return_value = 5
        mock_order_repo.get_user_total_spent.return_value = 250.0
        
        mock_user_repo = Mock()
        mock_user_repo.get_by_id.return_value = user
        
        service = OrderService(mock_order_repo, mock_user_repo)
        
        # Act
        result = service.get_user_statistics(1)
        
        # Assert
        assert result["total_orders"] == 5
        assert result["total_spent"] == 250.0
        assert result["average_order_value"] == 50.0
