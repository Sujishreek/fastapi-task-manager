from sqlalchemy.orm import Session
from app import models
from app.auth import hash_password


def create_user(db: Session, user):
    hashed = hash_password(user.password)

    new_user = models.User(
        username=user.username,
        email=user.email,
        password=hashed
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_task(db, title, user_id):

    new_task = models.Task(
        title=title,
        owner_id=user_id
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


def get_tasks(db, user_id):

    return db.query(models.Task).filter(
        models.Task.owner_id == user_id
    ).all()


def get_task(db, task_id, user_id):

    return db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == user_id
    ).first()


def update_task(db, task, completed):

    task.completed = completed

    db.commit()
    db.refresh(task)

    return task


def delete_task(db, task):

    db.delete(task)
    db.commit()