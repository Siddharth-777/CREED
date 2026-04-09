from fastapi import FastAPI

# Explicit model import ensures all tables are registered with Base before create_all
from app import models  # noqa: F401
from app.db import engine, Base
from app.routes import router

# Auto-create all tables on startup (no migrations needed)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CREED API",
    description="""
## Education to Industry Bridge System

### How to authenticate in Swagger UI:
1. Call **POST /register** to create an account.
2. Call **POST /login** (or use the **Authorize** button) with your credentials.
3. Paste the returned `access_token` into the **Authorize** dialog (Bearer token).
4. All protected endpoints will now work.
""",
    version="1.0.0",
)

app.include_router(router)


@app.get("/", tags=["Health"])
def root():
    return {"message": "CREED API is running"}
