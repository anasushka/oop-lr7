import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from clients.database import get_session
from clients.user_repository import UserRepository
from main import app
from models.user import Base
from shared.security import hash_password

TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_session():
    import models.booking  # noqa: F401
    import models.zone  # noqa: F401

    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_session] = override_get_session


@pytest.fixture(autouse=True)
def clean_db():
    import models.booking  # noqa: F401
    import models.zone  # noqa: F401

    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def db():
    import models.booking  # noqa: F401
    import models.zone  # noqa: F401

    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def regular_user(db):
    return UserRepository(db).create(
        email="user@example.com",
        hashed_password=hash_password("password123"),
        full_name="Regular User",
    )


@pytest.fixture
def admin_user(db):
    return UserRepository(db).create(
        email="admin@example.com",
        hashed_password=hash_password("adminpass"),
        full_name="Admin User",
        is_admin=True,
    )


def auth_header(client: TestClient, email: str, password: str) -> dict:
    resp = client.post("/auth/login", json={"email": email, "password": password})
    token = resp.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}
