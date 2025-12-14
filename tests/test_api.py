from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


class TestUserEndpoints:
    """Integration tests for User API endpoints"""
    
    def test_create_user(self):
        """Test user creation endpoint"""
        response = client.post(
            "/api/users/",
            json={
                "email": "integration@test.com",
                "password": "testpass123",
                "full_name": "Integration Test"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "integration@test.com"
        assert data["full_name"] == "Integration Test"
        assert "id" in data
        assert "hashed_password" not in data  # Should not expose password
    
    def test_get_user(self):
        """Test get user endpoint"""
        # First create a user
        create_response = client.post(
            "/api/users/",
            json={
                "email": "gettest@test.com",
                "password": "testpass123"
            }
        )
        user_id = create_response.json()["id"]
        
        # Then get the user
        response = client.get(f"/api/users/{user_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "gettest@test.com"
    
    def test_create_duplicate_user(self):
        """Test creating user with duplicate email"""
        email = "duplicate@test.com"
        
        # Create first user
        client.post(
            "/api/users/",
            json={"email": email, "password": "pass123"}
        )
        
        # Try to create duplicate
        response = client.post(
            "/api/users/",
            json={"email": email, "password": "pass123"}
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]


class TestOrderEndpoints:
    """Integration tests for Order API endpoints"""
    
    def test_create_order(self):
        """Test order creation endpoint"""
        # First create a user
        user_response = client.post(
            "/api/users/",
            json={
                "email": "ordertest@test.com",
                "password": "testpass123"
            }
        )
        user_id = user_response.json()["id"]
        
        # Create order
        response = client.post(
            f"/api/orders/?user_id={user_id}",
            json={
                "product_name": "Test Product",
                "quantity": 5,
                "unit_price": 10.0
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["product_name"] == "Test Product"
        assert data["quantity"] == 5
        assert data["total_amount"] == 50.0
        assert data["status"] == "pending"
    
    def test_get_user_orders(self):
        """Test getting user's orders"""
        # Create user
        user_response = client.post(
            "/api/users/",
            json={"email": "userorders@test.com", "password": "pass123"}
        )
        user_id = user_response.json()["id"]
        
        # Create two orders
        for i in range(2):
            client.post(
                f"/api/orders/?user_id={user_id}",
                json={
                    "product_name": f"Product {i}",
                    "quantity": i + 1,
                    "unit_price": 10.0
                }
            )
        
        # Get user orders
        response = client.get(f"/api/orders/user/{user_id}")
        assert response.status_code == 200
        orders = response.json()
        assert len(orders) == 2
    
    def test_complete_order(self):
        """Test completing an order"""
        # Create user and order
        user_response = client.post(
            "/api/users/",
            json={"email": "completeorder@test.com", "password": "pass123"}
        )
        user_id = user_response.json()["id"]
        
        order_response = client.post(
            f"/api/orders/?user_id={user_id}",
            json={
                "product_name": "Test Product",
                "quantity": 1,
                "unit_price": 20.0
            }
        )
        order_id = order_response.json()["id"]
        
        # Complete the order
        response = client.post(f"/api/orders/{order_id}/complete")
        assert response.status_code == 200
        assert response.json()["status"] == "completed"
    
    def test_cancel_order(self):
        """Test cancelling an order"""
        # Create user and order
        user_response = client.post(
            "/api/users/",
            json={"email": "cancelorder@test.com", "password": "pass123"}
        )
        user_id = user_response.json()["id"]
        
        order_response = client.post(
            f"/api/orders/?user_id={user_id}",
            json={
                "product_name": "Test Product",
                "quantity": 1,
                "unit_price": 20.0
            }
        )
        order_id = order_response.json()["id"]
        
        # Cancel the order
        response = client.post(f"/api/orders/{order_id}/cancel")
        assert response.status_code == 200
        assert response.json()["status"] == "cancelled"
    
    def test_user_statistics(self):
        """Test getting user order statistics"""
        # Create user
        user_response = client.post(
            "/api/users/",
            json={"email": "stats@test.com", "password": "pass123"}
        )
        user_id = user_response.json()["id"]
        
        # Create and complete orders
        for i in range(3):
            order_response = client.post(
                f"/api/orders/?user_id={user_id}",
                json={
                    "product_name": f"Product {i}",
                    "quantity": 1,
                    "unit_price": 10.0
                }
            )
            order_id = order_response.json()["id"]
            client.post(f"/api/orders/{order_id}/complete")
        
        # Get statistics
        response = client.get(f"/api/orders/user/{user_id}/statistics")
        assert response.status_code == 200
        stats = response.json()
        assert stats["total_orders"] == 3
        assert stats["total_spent"] == 30.0


class TestHealthEndpoints:
    """Test health check endpoints"""
    
    def test_root(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
    
    def test_health(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
