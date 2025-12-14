# FastAPI Three-Layer Architecture - Complete Example

Complete production-ready example demonstrating clean architecture with Router → Service → Repository pattern, including Users and Orders with relationships.

## Project Structure

```
app/
├── main.py                    # FastAPI app initialization
├── config.py                  # Pydantic Settings configuration
├── database.py                # Database setup & session
├── dependencies.py            # Dependency injection
│
├── models/                    # SQLAlchemy models (database)
│   ├── user.py               # User model with orders relationship
│   └── order.py              # Order model with user relationship
│
├── schemas/                   # Pydantic schemas (validation)
│   ├── user.py               # UserCreate, UserUpdate, UserResponse
│   └── order.py              # OrderCreate, OrderUpdate, OrderResponse
│
├── repositories/              # Database operations
│   ├── user.py               # User CRUD operations
│   └── order.py              # Order CRUD operations + aggregations
│
├── services/                  # Business logic
│   ├── user.py               # User business rules (auth, validation)
│   └── order.py              # Order business rules (validation, status transitions)
│
├── routers/                   # API endpoints
│   ├── users.py              # User endpoints
│   └── orders.py             # Order endpoints
│
tests/
├── test_user_service.py       # Unit tests for UserService
├── test_order_service.py      # Unit tests for OrderService
└── test_api.py               # Integration tests for API endpoints
```

## Features Demonstrated

### Architecture Patterns
✅ **Three-Layer Architecture** - Clean separation of concerns
✅ **Dependency Injection** - FastAPI's DI system throughout
✅ **Repository Pattern** - Abstract database operations
✅ **Service Layer** - All business logic centralized
✅ **Model Separation** - SQLAlchemy (DB) vs Pydantic (API)

### Business Logic Examples
✅ **Validation** - Email uniqueness, quantity limits, minimum values
✅ **Calculations** - Automatic total amount calculation
✅ **Status Transitions** - Order workflow (pending → completed/cancelled)
✅ **Relationships** - User has many orders
✅ **Aggregations** - User statistics (total orders, total spent, averages)

### Security & Best Practices
✅ **Password Hashing** - Using bcrypt
✅ **Configuration Management** - Pydantic Settings with .env
✅ **Error Handling** - Consistent error responses
✅ **Proper HTTP Status Codes** - 200, 201, 204, 400, 404
✅ **Input Validation** - Pydantic validators

### Testing
✅ **Unit Tests** - Service layer with mocked repositories
✅ **Integration Tests** - API endpoints with TestClient
✅ **Test Coverage** - User and Order services

## Layer Responsibilities

### Router Layer (routers/)
**Responsibility**: HTTP handling ONLY
- Receive requests
- Validate input with Pydantic
- Call service layer
- Return appropriate HTTP responses
- Convert exceptions to HTTPException
- **NO business logic**

### Service Layer (services/)
**Responsibility**: ALL business logic
- Business rule validation
- Data processing and calculations
- Orchestrate multiple repository calls
- Enforce business constraints
- Independent of HTTP/FastAPI
- Reusable across contexts (API, CLI, background jobs)

### Repository Layer (repositories/)
**Responsibility**: Database operations ONLY
- Simple CRUD operations
- Database queries
- Return SQLAlchemy models
- **NO business logic**
- **NO validation beyond database constraints**

## Setup & Run

```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment example
cp .env.example .env

# Run the application
uvicorn app.main:app --reload

# Run tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html
```

## API Endpoints

### Users
- `POST /api/users/` - Create user
- `GET /api/users/{user_id}` - Get user by ID
- `GET /api/users/` - Get all users (paginated)
- `PUT /api/users/{user_id}` - Update user
- `DELETE /api/users/{user_id}` - Delete user

### Orders
- `POST /api/orders/?user_id={user_id}` - Create order
- `GET /api/orders/{order_id}` - Get order by ID
- `GET /api/orders/` - Get all orders (with optional status filter)
- `GET /api/orders/user/{user_id}` - Get user's orders
- `PUT /api/orders/{order_id}` - Update order
- `POST /api/orders/{order_id}/complete` - Mark order as completed
- `POST /api/orders/{order_id}/cancel` - Cancel order
- `DELETE /api/orders/{order_id}` - Delete order
- `GET /api/orders/user/{user_id}/statistics` - Get user order statistics

## Example Requests

### Create User
```bash
curl -X POST "http://localhost:8000/api/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepass123",
    "full_name": "John Doe"
  }'
```

### Create Order
```bash
curl -X POST "http://localhost:8000/api/orders/?user_id=1" \
  -H "Content-Type: application/json" \
  -d '{
    "product_name": "Laptop",
    "quantity": 2,
    "unit_price": 999.99
  }'
```

### Complete Order
```bash
curl -X POST "http://localhost:8000/api/orders/1/complete"
```

### Get User Statistics
```bash
curl "http://localhost:8000/api/orders/user/1/statistics"
```

## Interactive Documentation

Access Swagger UI at: **http://localhost:8000/docs**
Access ReDoc at: **http://localhost:8000/redoc**

## Business Rules Implemented

### User Rules
- Email must be unique
- Password hashed before storage (bcrypt)
- Inactive users cannot create orders

### Order Rules
- Maximum quantity: 1000 units per order
- Minimum order value: $1.00
- Total automatically calculated from quantity × unit_price
- Status workflow:
  - `pending` → can transition to `completed` or `cancelled`
  - `completed` → cannot be changed
  - `cancelled` → cannot be changed
- Cannot update completed or cancelled orders
- Cannot delete completed orders

## Testing Strategy

### Unit Tests (tests/test_*_service.py)
- Test business logic in isolation
- Mock repository dependencies
- Fast execution
- High coverage of edge cases

```bash
# Run unit tests only
pytest tests/test_user_service.py tests/test_order_service.py
```

### Integration Tests (tests/test_api.py)
- Test complete API workflows
- Use TestClient
- Test actual HTTP responses
- Verify end-to-end functionality

```bash
# Run integration tests
pytest tests/test_api.py
```

## Architecture Benefits

✅ **Testability** - Each layer can be tested independently
✅ **Maintainability** - Clear separation makes changes easier
✅ **Scalability** - Structure supports growth
✅ **Reusability** - Business logic works anywhere (API, CLI, jobs)
✅ **Debugging** - Know exactly where to look for issues
✅ **Team Collaboration** - Clear boundaries for different developers

## Key Learnings

1. **Keep routers thin** - 5-15 lines max, just HTTP handling
2. **Put logic in services** - All validation, calculations, orchestration
3. **Repositories are simple** - Just database operations, no logic
4. **Use dependency injection** - Makes testing and flexibility easy
5. **Separate models** - SQLAlchemy for DB, Pydantic for API
6. **Test services** - That's where your logic lives
7. **Business rules in one place** - Service layer, not scattered

## Common Patterns Demonstrated

- **Eager Loading**: Using `joinedload()` to avoid N+1 queries
- **Aggregations**: Sum, count operations in repository
- **Status Machines**: Order status transitions with validation
- **Error Handling**: ValueError in service → HTTPException in router
- **Pagination**: Skip/limit parameters throughout
- **Relationships**: One-to-many (User → Orders)

## Next Steps

To extend this example:
1. Add authentication/authorization
2. Add more entities (Products, Categories, etc.)
3. Implement background tasks (email notifications)
4. Add caching layer
5. Implement API versioning
6. Add logging and monitoring
7. Create Docker setup



# local run
tar -xzf example_project_complete.tar.gz
cd example_project
pip install -r requirements.txt
uvicorn app.main:app --reload
