from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from ..database import Base 
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from ..main import app
from ..models import Todos, Users
import pytest 
from ..routers.auth import bcrypt_context

SQLALCHMEY_DATABASE_URL = "sqlite:///./testdb.db"
engine = create_engine(SQLALCHMEY_DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
def overide_get_current_user():
    return {"username": "testuser", "id": 1, "role": "admin"}

client = TestClient(app)

@pytest.fixture
def test_todo():
    # Clear all todos before adding a new one
    db = TestingSessionLocal()
    db.query(Todos).delete()
    db.commit()

    # Add the test todo
    todo = Todos(
        title="Test Todo",
        description="This is a test todo item",
        priority=1,
        complete=False,
        owner_id=1
    )
    db.add(todo)
    db.commit()
    yield todo

    # Cleanup after the test
    db.query(Todos).delete()
    db.commit()
    db.close()



@pytest.fixture
def test_user():
    db = TestingSessionLocal()
    user = Users(
        username="testuser",
        email="test@test.com",
        first_name="Test",
        last_name="User",
        hashed_password=bcrypt_context.hash("testpassword"),
        role="admin"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user

    db.query(Users).delete()
    db.commit()
    db.close()

