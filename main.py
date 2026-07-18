from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from schemas import StudentCreate, StudentUpdate
from service import (
    get_students,
    get_student,
    create_student,
    update_student
)
from exception import http_exception_handler
from fastapi.exceptions import HTTPException
Base.metadata.create_all(bind=engine)
app = FastAPI(
    title="Student Management API"
)
app.add_exception_handler(
    HTTPException,
    http_exception_handler
)
@app.get("/")
def home():
    return {
        "message": "Student Management API is running"
    }
@app.get("/students")
def read_students(
    keyword: str = None,
    class_id: int = None,
    db: Session = Depends(get_db)
):
    return get_students(
        db,
        keyword,
        class_id
    )
@app.get("/students/{student_id}")
def read_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    return get_student(
        student_id,
        db
    )
@app.post("/students", status_code=201)
def add_student(
    student: StudentCreate,
    db: Session = Depends(get_db)
):
    return create_student(
        student,
        db
    )
@app.put("/students/{student_id}")
def edit_student(
    student_id: int,
    student: StudentUpdate,
    db: Session = Depends(get_db)
):
    return update_student(
        student_id,
        student,
        db
    )