# Architecture Flow Documentation

## Data Flow Example: Creating a User

```
1. HTTP Request comes in
   POST /api/users/
   Body: {"email": "user@example.com", "password": "secret123"}

2. ROUTER LAYER (routers/users.py)
   ├─ Receives request
   ├─ Pydantic validates input → UserCreate schema
   ├─ Calls: user_service.create_user(user_data)
   └─ Converts result to UserResponse, returns HTTP 201

3. SERVICE LAYER (services/user.py)
   ├─ Receives: UserCreate object
   ├─ Business Logic:
   │  ├─ Check if email exists (calls repository)
   │  ├─ Hash password with bcrypt
   │  └─ Validate business rules
   ├─ Calls: user_repo.create(email, hashed_password, full_name)
   └─ Returns: User (SQLAlchemy model)

4. REPOSITORY LAYER (repositories/user.py)
   ├─ Receives: email, hashed_password, full_name
   ├─ Creates SQLAlchemy User model
   ├─ Saves to database
   └─ Returns: User (SQLAlchemy model)

5. Response flows back up
   Repository → Service → Router → HTTP Response
```

## Why This Works

### Router stays thin (5-10 lines)
```python
@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    try:
        user = user_service.create_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
```
**Only does**: Receive → Validate → Call service → Return

### Service has all the logic
```python
def create_user(self, user_data: UserCreate) -> User:
    # Business rule: Email must be unique
    existing_user = self.user_repo.get_by_email(user_data.email)
    if existing_user:
        raise ValueError("Email already registered")
    
    # Business logic: Hash password
    hashed_password = pwd_context.hash(user_data.password)
    
    # Create via repository
    return self.user_repo.create(
        email=user_data.email,
        hashed_password=hashed_password,
        full_name=user_data.full_name
    )
```
**Does**: Validates rules → Processes data → Orchestrates

### Repository is simple CRUD
```python
def create(self, email: str, hashed_password: str, full_name: Optional[str] = None) -> User:
    user = User(email=email, hashed_password=hashed_password, full_name=full_name)
    self.db.add(user)
    self.db.commit()
    self.db.refresh(user)
    return user
```
**Only does**: Database operations

## Dependency Injection Flow

```
Request comes in
    ↓
Router needs UserService
    ↓
FastAPI calls: get_user_service()
    ↓
get_user_service needs UserRepository
    ↓
FastAPI calls: get_user_repository()
    ↓
get_user_repository needs Database Session
    ↓
FastAPI calls: get_db()
    ↓
Creates Session → Creates Repository → Creates Service
    ↓
Injects Service into Router
    ↓
Request handled
    ↓
Session closed automatically
```

## Common Mistakes to Avoid

❌ **Business logic in router**
```python
@router.post("/users/")
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    # DON'T DO THIS - business logic in router
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(400, "Email exists")
    hashed = pwd_context.hash(user_data.password)
    user = User(email=user_data.email, hashed_password=hashed)
    db.add(user)
    db.commit()
```

✅ **Correct approach**
```python
@router.post("/users/")
def create_user(user_data: UserCreate, service: UserService = Depends(get_user_service)):
    # Router just delegates to service
    try:
        return service.create_user(user_data)
    except ValueError as e:
        raise HTTPException(400, str(e))
```

❌ **Repository with business logic**
```python
def create(self, email, password):
    # DON'T DO THIS - password hashing is business logic
    hashed = pwd_context.hash(password)
    user = User(email=email, hashed_password=hashed)
    self.db.add(user)
```

✅ **Correct approach**
```python
def create(self, email, hashed_password):
    # Repository just saves - receives already-hashed password
    user = User(email=email, hashed_password=hashed_password)
    self.db.add(user)
    self.db.commit()
```

## When to Use Each Layer

### Add to Router when:
- New API endpoint needed
- Different HTTP method for existing resource
- Need to change status codes or response format

### Add to Service when:
- New business rule needed
- Need to orchestrate multiple repositories
- Complex validation beyond Pydantic
- Need to reuse logic in different contexts

### Add to Repository when:
- New database query needed
- Different way to fetch data
- New table/model to interact with

## Testing Strategy

```python
# Test Service (mock repository)
def test_create_user_duplicate_email():
    mock_repo = Mock()
    mock_repo.get_by_email.return_value = User(id=1, email="exists@test.com")
    
    service = UserService(mock_repo)
    
    with pytest.raises(ValueError, match="Email already registered"):
        service.create_user(UserCreate(email="exists@test.com", password="pass"))

# Test Router (use TestClient)
def test_create_user_endpoint():
    response = client.post("/api/users/", json={
        "email": "test@example.com",
        "password": "secret123"
    })
    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"
```

## Summary

**Router** = HTTP boundary (thin)
**Service** = Your application (fat - all logic here)
**Repository** = Database boundary (thin)

This keeps everything organized, testable, and maintainable.
