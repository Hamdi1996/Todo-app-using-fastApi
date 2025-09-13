from typing import Annotated
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Path, Request
from pydantic import BaseModel, Field
from ..models import Todos
from ..database import  SessionLocal
from .auth import get_current_user
from starlette.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="TodoApp/templates")


router = APIRouter(
    prefix="/todos",
    tags=["todos"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally: 
        db.close()
#Annotated[Session, Depends(get_db)] this called dependency injection
user_dependency = Annotated[dict, Depends(get_current_user)]
db_dependency = Annotated[Session, Depends(get_db)]

class ToddoRquest(BaseModel):
    title: str = Field(min_length=5, max_length=50)
    description: str = Field(min_length=10, max_length=200)
    priority:int = Field(gt=0, le=100)
    complete: bool = False

def redirect_to_login():
    redirect_response = RedirectResponse(url="/auth/login-page", status_code=status.HTTP_302_FOUND)
    redirect_response.delete_cookie(key="access_token")
    return redirect_response

#### Pages ####
@router.get("/todo-page")
async def render_todo_page(
    request: Request,
    user: user_dependency,
    db: db_dependency
):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        if user is None:
            return redirect_to_login()
        todos = db.query(Todos).filter(Todos.owner_id == user.get('id')).all()
        return templates.TemplateResponse("todo.html", {"request": request, "todos": todos, 'user': user})
    except :
        return redirect_to_login()


## Endpoints ##

@router.get("/")
def read_all(user: user_dependency, db: db_dependency): # type: ignore
    todos = db.query(Todos).filter(Todos.owner_id == user.get('id')).all()
    return todos

@router.get("/todo/{todo_id}", status_code=status.HTTP_200_OK)
async def read_todo(
    user: user_dependency,
    todo_id: int,
    db: Annotated[Session, Depends(get_db)]
):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    todo = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get('id')).first()
    if todo:
        return todo

    raise HTTPException(status_code=404, detail="Todo not found")


@router.post("/todo", status_code=status.HTTP_201_CREATED)
async def create_todo(user: user_dependency, todo: ToddoRquest, db: Annotated[Session, Depends(get_db)]):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    
    new_todo = Todos(**todo.dict(), owner_id=user.get('id'))
    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)
    return new_todo


@router.put("/todo/{todo_id}", status_code=status.HTTP_202_ACCEPTED)
async def update_todo(user: user_dependency, todo_id: int, todo: ToddoRquest, db: Annotated[Session, Depends(get_db)]):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    
    existing_todo = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get('id')).first()
    if not existing_todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    for key, value in todo.dict().items():
        setattr(existing_todo, key, value)
    
    db.commit()
    db.refresh(existing_todo)
    return existing_todo


@router.delete("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    user: user_dependency,
    todo_id: int,
    db: Annotated[Session, Depends(get_db)]
):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    # Delete the todo (returns number of deleted rows)
    deleted_count = db.query(Todos).filter(
        Todos.id == todo_id,
        Todos.owner_id == user.get('id')
    ).delete()

    if not deleted_count:
        raise HTTPException(status_code=404, detail="Todo not found")

    db.commit()
    return None