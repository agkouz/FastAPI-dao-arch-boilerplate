from fastapi import FastAPI
from app.routers import users, orders
from app.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FastAPI Example - Complete Architecture",
    description="Three-layer architecture with Users and Orders",
    version="1.0.0"
)

# Include routers
app.include_router(users.router, prefix="/api")
app.include_router(orders.router, prefix="/api")


@app.get("/")
def root():
    return {
        "message": "FastAPI Complete Example - Three-Layer Architecture",
        "endpoints": {
            "users": "/api/users",
            "orders": "/api/orders",
            "docs": "/docs"
        }
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
