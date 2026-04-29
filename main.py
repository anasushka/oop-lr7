from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

from api import admin, auth, bookings, zones
from clients.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Coworking Management System",
    description=(
        "Backend API for managing coworking spaces.\n\n"
        "**How to authenticate in Swagger UI:**\n"
        "1. Call `POST /auth/register` to create an account\n"
        "2. Call `POST /auth/login` to receive a JWT token\n"
        "3. Click the **Authorize** button (🔒) at the top of this page\n"
        "4. Paste the token value into the **HTTPBearer** field and click Authorize"
    ),
    version="1.0.0",
    lifespan=lifespan,
)


def custom_openapi() -> dict[str, Any]:
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    # FastAPI auto-generates securityScheme named "HTTPBearer" for routes
    # that use HTTPBearer dependency. We keep that name so Swagger sends
    # the token correctly on every request.
    schema.setdefault("components", {})
    schema["components"].setdefault("securitySchemes", {})
    schema["components"]["securitySchemes"]["HTTPBearer"] = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }
    schema["security"] = [{"HTTPBearer": []}]
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi  # type: ignore[method-assign]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(zones.router, prefix="/zones", tags=["Zones"])
app.include_router(bookings.router, prefix="/bookings", tags=["Bookings"])
app.include_router(admin.router, prefix="/admin", tags=["Administration"])
