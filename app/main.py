from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError

from app.database import engine, Base, SessionLocal
from app import models, schemas, crud
from app.auth import verify_password, create_access_token


app = FastAPI()

# Static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Templates
templates = Jinja2Templates(directory="app/templates")

# Create database tables
Base.metadata.create_all(bind=engine)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"


# Database connection
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# Home page
@app.get("/", response_class=HTMLResponse)
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# Register API
@app.post("/register")
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):

    existing_user = crud.get_user_by_email(db, user.email)

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    return crud.create_user(db, user)


# Login API
@app.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):

    db_user = crud.get_user_by_email(db, user.email)

    if not db_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if not verify_password(user.password, db_user.password):
        raise HTTPException(
            status_code=401,
            detail="Wrong password"
        )

    access_token = create_access_token(
        data={"sub": db_user.email}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# JWT Current User
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    credentials_exception = HTTPException(
        status_code=401,
        detail="Invalid token"
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        email = payload.get("sub")

        if email is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = crud.get_user_by_email(db, email)

    if user is None:
        raise credentials_exception

    return user


# Profile
@app.get("/profile")
def profile():

    return {
        "message": "Profile working"
    }


# Create Task
@app.post("/tasks")
def create_task(
    task: schemas.TaskCreate,
    db: Session = Depends(get_db)
):

    current_user = {"id": 1}

    return crud.create_task(
        db,
        task.title,
        current_user["id"]
    )


# Get Tasks
@app.get("/tasks")
def get_tasks(
    db: Session = Depends(get_db)
):

    current_user = {"id": 1}

    return crud.get_tasks(
        db,
        current_user["id"]
    )


# Update Task
@app.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    update: schemas.TaskUpdate,
    db: Session = Depends(get_db)
):

    current_user = {"id": 1}

    task = crud.get_task(
        db,
        task_id,
        current_user["id"]
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )


    return crud.update_task(
        db,
        task,
        update.completed
    )


# Delete Task
@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db)
):

    current_user = {"id": 1}

    task = crud.get_task(
        db,
        task_id,
        current_user["id"]
    )

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    crud.delete_task(db, task)

    return {
        "message": "Task deleted"
    }


@app.get("/test")
def test():
    return {"message": "JWT working"}