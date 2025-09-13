from .utils import *
from ..routers.users import get_db, get_current_user
from fastapi import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = overide_get_current_user


def test_return_user(test_user):
    response = client.get("/users")
    print(response.json())
    assert response.status_code == status.HTTP_200_OK
    assert response.json()['username'] == 'testuser'
    assert response.json()['email'] == 'test@test.com'
    assert response.json()['first_name'] == 'Test'
    assert response.json()['last_name'] == 'User'
    assert response.json()['role'] == 'admin'   


def test_change_password(test_user):
    request_data = {
        "password": "testpassword",
        "new_password": "newtestpassword"
    }
    
    response = client.put("/users/password", json=request_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    db = TestingSessionLocal()
    updated_user = db.query(Users).filter(Users.id == test_user.id).first()
    assert updated_user is not None
    assert bcrypt_context.verify("newtestpassword", updated_user.hashed_password)

def test_change_password_incorrect_old_password(test_user):
    request_data = {
        "password": "wrongpassword",
        "new_password": "newtestpassword"
    }
    
    response = client.put("/users/password", json=request_data)
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json() == {"detail": "Incorrect password"}