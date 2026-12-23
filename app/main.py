from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models, database, schemas

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="EduCore - Student & Course Management System")
templates = Jinja2Templates(directory="app/templates")

# --- Health Endpoint (Crucial for Azure/CI Verification) ---
@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "educore-web"}

# --- Module 1: Analytics Dashboard ---
@app.get("/")
def dashboard(request: Request, db: Session = Depends(database.get_db)):
    total_students = db.query(models.Student).count()
    total_courses = db.query(models.Course).count()
    total_enrollments = db.query(models.Enrollment).count()

    graded = db.query(models.Enrollment).filter(models.Enrollment.grade.isnot(None)).all()
    avg_gpa = round(
        sum(models.GRADE_POINTS.get(e.grade, 0) for e in graded) / len(graded), 2
    ) if graded else 0.0

    # Department breakdown for chart
    dept_counts = db.query(models.Student.department, func.count(models.Student.id)).group_by(models.Student.department).all()
    dept_labels = [d[0] for d in dept_counts]
    dept_values = [d[1] for d in dept_counts]

    # Grade distribution for chart
    grade_counts = {g: 0 for g in ["A", "B", "C", "D", "F"]}
    for e in graded:
        if e.grade in grade_counts:
            grade_counts[e.grade] += 1

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "total_students": total_students,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "avg_gpa": avg_gpa,
        "dept_labels": dept_labels,
        "dept_values": dept_values,
        "grade_labels": list(grade_counts.keys()),
        "grade_values": list(grade_counts.values()),
    })

# --- Module 2: Student Management ---
@app.get("/students")
def list_students(request: Request, q: str = "", db: Session = Depends(database.get_db)):
    query = db.query(models.Student)
    if q:
        query = query.filter(
            (models.Student.name.ilike(f"%{q}%")) |
            (models.Student.roll_no.ilike(f"%{q}%")) |
            (models.Student.department.ilike(f"%{q}%"))
        )
    students = query.all()
    return templates.TemplateResponse("students.html", {
        "request": request, "students": students, "search_query": q
    })

@app.post("/students/add")
def add_student(
    roll_no: str = Form(...),
    name: str = Form(...),
    email: str = Form(...),
    department: str = Form(...),
    semester: int = Form(1),
    db: Session = Depends(database.get_db),
):
    student = models.Student(roll_no=roll_no, name=name, email=email, department=department, semester=semester)
    db.add(student)
    db.commit()
    return RedirectResponse(url="/students", status_code=303)

@app.post("/students/delete/{student_id}")
def delete_student(student_id: int, db: Session = Depends(database.get_db)):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if student:
        db.delete(student)
        db.commit()
    return RedirectResponse(url="/students", status_code=303)

# --- Module 3: Course Management ---
@app.get("/courses")
def list_courses(request: Request, db: Session = Depends(database.get_db)):
    courses = db.query(models.Course).all()
    return templates.TemplateResponse("courses.html", {"request": request, "courses": courses})

@app.post("/courses/add")
def add_course(
    code: str = Form(...),
    title: str = Form(...),
    instructor: str = Form(...),
    credits: int = Form(3),
    capacity: int = Form(40),
    db: Session = Depends(database.get_db),
):
    course = models.Course(code=code, title=title, instructor=instructor, credits=credits, capacity=capacity)
    db.add(course)
    db.commit()
    return RedirectResponse(url="/courses", status_code=303)

# --- Module 4: Enrollments & Grading ---
@app.get("/enrollments")
def list_enrollments(request: Request, db: Session = Depends(database.get_db)):
    enrollments = db.query(models.Enrollment).all()
    students = db.query(models.Student).all()
    courses = db.query(models.Course).all()
    return templates.TemplateResponse("enrollments.html", {
        "request": request, "enrollments": enrollments, "students": students, "courses": courses
    })

@app.post("/enrollments/add")
def add_enrollment(
    student_id: int = Form(...),
    course_id: int = Form(...),
    grade: str = Form(None),
    db: Session = Depends(database.get_db),
):
    clean_grade = grade if grade in models.GRADE_POINTS else None
    enrollment = models.Enrollment(student_id=student_id, course_id=course_id, grade=clean_grade)
    db.add(enrollment)
    db.commit()
    return RedirectResponse(url="/enrollments", status_code=303)

# --- JSON REST API Endpoints (for Automated Testing) ---
@app.get("/api/students")
def api_get_students(db: Session = Depends(database.get_db)):
    return db.query(models.Student).all()

@app.post("/api/students", status_code=201)
def api_create_student(payload: schemas.StudentCreate, db: Session = Depends(database.get_db)):
    existing = db.query(models.Student).filter(models.Student.roll_no == payload.roll_no).first()
    if existing:
        raise HTTPException(status_code=400, detail="Roll number already exists")
    student = models.Student(**payload.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student