from pydantic import BaseModel, EmailStr
from typing import Optional

class StudentCreate(BaseModel):
    roll_no: str
    name: str
    email: EmailStr
    department: str
    semester: int = 1

class CourseCreate(BaseModel):
    code: str
    title: str
    instructor: str
    credits: int = 3
    capacity: int = 40

class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int
    grade: Optional[str] = None