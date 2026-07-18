from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from models import Student, Classroom
from schemas import StudentCreate, StudentUpdate
def get_students(
    db: Session,
    keyword: str = None,
    class_id: int = None
):
    query = db.query(Student)
    if keyword:
        query = query.filter(
            or_(
                Student.student_code.contains(keyword),
                Student.full_name.contains(keyword),
                Student.email.contains(keyword)
            )
        )
    if class_id:
        query = query.filter(Student.class_id == class_id)
    students = query.all()
    return {
        "statusCode": 200,
        "message": "Lấy danh sách sinh viên thành công!",
        "data": students,
        "error": None,
        "timestamp": "2026-07-15T10:00:00Z",
        "path": "/students"
    }
def get_student(student_id: int, db: Session):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()
    if not student:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy sinh viên"
        )
    return {
        "statusCode": 200,
        "message": "Lấy chi tiết sinh viên thành công!",
        "data": student,
        "error": None,
        "timestamp": "2026-07-15T10:00:00Z",
        "path": f"/students/{student_id}"
    }
def create_student(student: StudentCreate, db: Session):
    classroom = db.query(Classroom).filter(
        Classroom.id == student.class_id
    ).first()
    if not classroom:
        raise HTTPException(404, "Không tìm thấy lớp học")
    if classroom.status != "active":
        raise HTTPException(400, "Lớp học không hoạt động")
    total = db.query(Student).filter(
        Student.class_id == student.class_id
    ).count()
    if total >= classroom.max_students:
        raise HTTPException(400, "Lớp học đã đầy")
    if db.query(Student).filter(
        Student.student_code == student.student_code
    ).first():
        raise HTTPException(400, "Mã sinh viên đã tồn tại")
    if db.query(Student).filter(
        Student.email == student.email
    ).first():
        raise HTTPException(400, "Email đã tồn tại")
    new_student = Student(**student.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return {
        "statusCode": 201,
        "message": "Thêm sinh viên thành công!",
        "data": new_student,
        "error": None,
        "timestamp": "2026-07-15T10:00:00Z",
        "path": "/students"
    }
def update_student(
    student_id: int,
    data: StudentUpdate,
    db: Session
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()
    if not student:
        raise HTTPException(404, "Không tìm thấy sinh viên")
    classroom = db.query(Classroom).filter(
        Classroom.id == data.class_id
    ).first()
    if not classroom:
        raise HTTPException(404, "Không tìm thấy lớp học")
    if classroom.status != "active":
        raise HTTPException(400, "Lớp học không hoạt động")
    total = db.query(Student).filter(
        Student.class_id == data.class_id
    ).count()
    if classroom.id != student.class_id and total >= classroom.max_students:
        raise HTTPException(400, "Lớp học đã đầy")
    check_code = db.query(Student).filter(
        Student.student_code == data.student_code,
        Student.id != student_id
    ).first()
    if check_code:
        raise HTTPException(400, "Mã sinh viên đã tồn tại")
    check_email = db.query(Student).filter(
        Student.email == data.email,
        Student.id != student_id
    ).first()
    if check_email:
        raise HTTPException(400, "Email đã tồn tại")
    student.student_code = data.student_code
    student.full_name = data.full_name
    student.email = data.email
    student.age = data.age
    student.gender = data.gender
    student.class_id = data.class_id
    db.commit()
    db.refresh(student)
    return {
        "statusCode": 200,
        "message": "Cập nhật sinh viên thành công!",
        "data": student,
        "error": None,
        "timestamp": "2026-07-15T10:00:00Z",
        "path": f"/students/{student_id}"
    }