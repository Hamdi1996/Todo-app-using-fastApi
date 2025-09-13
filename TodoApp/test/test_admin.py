from .utils import *
from ..routers.admin import get_db, get_current_user
from fastapi import status
from ..models import Todos

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = overide_get_current_user


def test_admin_read_all_authenticated(test_todo):
    response = client.get("/admin/todo")
    assert response.status_code == status.HTTP_200_OK
    expected_data =[{'priority': 1, 'id': 1, 'owner_id': 1, 'title': 'Test Todo', 'description': 'This is a test todo item', 'complete': False}]
    assert response.json() == expected_data
    


def test_admin_delete_todo(test_todo):
    response = client.delete("/admin/todo/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    db = TestingSessionLocal()
    todo = db.query(Todos).filter(Todos.id == 1).first()
    assert todo is None  # Ensure the todo was deleted

def test_admin_delete_todo_not_found():
    response = client.delete("/admin/todo/999")  # Assuming 999 does not exist
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}