from datetime import datetime, timedelta
from pydantic import BaseModel
from fastapi import APIRouter, Depends, status, HTTPException, Request
from ..models import Users
from passlib.context import CryptContext
from ..database import  SessionLocal
from sqlalchemy.orm import Session
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt
from fastapi.templating import Jinja2Templates


router = APIRouter(prefix='/auth', tags=['auth'])
SECRET_KEY='8c670347391a77cebbe6849fa72e4a231e761939a6e41c25fb481ca841253207'
ALGORITHM='HS256'

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# OAuth2 scheme for token authentication
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")

class CreateUserRequest(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str
    role:str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally: 
        db.close()

templates = Jinja2Templates(directory="TodoApp/templates")

## Pages ##
@router.get("/login-page", response_class=templates.TemplateResponse)
def render_login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.get("/register-page", response_class=templates.TemplateResponse)
def render_register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

## Endpoints ##
def authenticate_user(password: str, username: str, db):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user


def create_access_token(username: str, user_id: int,role: str, expires_delta=timedelta):
    encode = {"sub": username, "id": user_id, "role": role}
    expires = datetime.utcnow() + expires_delta 
    encode.update({"exp": expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        user_role: str = payload.get("role")
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        return {"username": username, "id": user_id, 'user_role': user_role}
    except jwt.JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_user(db:Annotated[Session, Depends(get_db)], create_user_request: CreateUserRequest):
    new_user = Users(
        username=create_user_request.username,
        email=create_user_request.email,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        role=create_user_request.role,
        hashed_password= bcrypt_context.hash(create_user_request.password), 
        is_active=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm , Depends()], db: Annotated[Session, Depends(get_db)]):
    user = authenticate_user(form_data.password, form_data.username, db)
    if not user:
         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=30))
    return {"access_token": token, "token_type": "bearer"}

  