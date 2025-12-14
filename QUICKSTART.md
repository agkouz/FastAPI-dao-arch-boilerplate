# Quick Start Guide

## 1. Installation

```bash
# Clone/extract the project
cd example_project

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env if needed (defaults work for local development)
```

## 3. Run the Application

```bash
# Start the server
uvicorn app.main:app --reload

# Server runs at: http://localhost:8000
```

## 4. Test the API

### Option 1: Interactive Docs (Easiest)
Open in browser: **http://localhost:8000/docs**

### Option 2: cURL Examples

**Create a user:**
```bash
curl -X POST "http://localhost:8000/api/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "password": "pass123",
    "full_name": "Alice Smith"
  }'
```

**Create an order:**
```bash
# Replace user_id=1 with the ID from the user you created
curl -X POST "http://localhost:8000/api/orders/?user_id=1" \
  -H "Content-Type: application/json" \
  -d '{
    "product_name": "Laptop",
    "quantity": 2,
    "unit_price": 999.99
  }'
```

**Get user's orders:**
```bash
curl "http://localhost:8000/api/orders/user/1"
```

**Complete an order:**
```bash
# Replace order_id=1 with your order ID
curl -X POST "http://localhost:8000/api/orders/1/complete"
```

**Get user statistics:**
```bash
curl "http://localhost:8000/api/orders/user/1/statistics"
```

## 5. Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_user_service.py
```

## 6. Explore the Code

Start with these files in order:

1. **app/main.py** - See how everything connects
2. **app/routers/users.py** - See how endpoints are defined
3. **app/services/user.py** - See where business logic lives
4. **app/repositories/user.py** - See database operations
5. **app/models/user.py** - See database schema
6. **app/schemas/user.py** - See API request/response formats

Then explore the Order module (same pattern):
- app/routers/orders.py
- app/services/order.py
- app/repositories/order.py

## 7. Common Workflows

### Adding a New Entity

1. Create model in `models/` (SQLAlchemy)
2. Create schemas in `schemas/` (Pydantic)
3. Create repository in `repositories/` (CRUD operations)
4. Create service in `services/` (business logic)
5. Create router in `routers/` (API endpoints)
6. Add router to `main.py`
7. Add dependency in `dependencies.py`

### Adding a New Endpoint

1. Add method in repository (if new query needed)
2. Add method in service (add business logic)
3. Add endpoint in router (HTTP handling)

### Adding Business Rule

**Always add in service layer:**
```python
# In service method
if some_condition:
    raise ValueError("Business rule violated")
```

**Router catches it:**
```python
try:
    result = service.method()
except ValueError as e:
    raise HTTPException(400, str(e))
```

## Troubleshooting

**Database errors:**
- Delete `app.db` and restart to recreate fresh database

**Import errors:**
- Make sure you're in the project root directory
- Check that `__init__.py` files exist in all package directories

**Port already in use:**
- Use different port: `uvicorn app.main:app --reload --port 8001`

**Tests failing:**
- Delete `app.db` before running tests
- Make sure all dependencies installed: `pip install -r requirements.txt`

## Next Steps

1. Read **README.md** for full documentation
2. Read **ARCHITECTURE.md** for detailed flow explanations
3. Study the test files to understand testing patterns
4. Try adding a new entity (e.g., Products, Categories)
5. Implement authentication following the same patterns
