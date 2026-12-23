from sqlalchemy import Column, Integer, String, ForeignKey, Float
from sqlalchemy.orm import relationship
from .database import Base

GRADE_POINTS = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    roll_no = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    department = Column(String, nullable=False)
    semester = Column(Integer, default=1)
    enrollments = relationship("Enrollment", back_populates="student", cascade="all, delete")

class Course(Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    instructor = Column(String, nullable=False)
    credits = Column(Integer, default=3)
    capacity = Column(Integer, default=40)
    enrollments = relationship("Enrollment", back_populates="course", cascade="all, delete")

class Enrollment(Base):
    __tablename__ = "enrollments"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    grade = Column(String, nullable=True)  # A, B, C, D, F, or None

    student = relationship("Student", back_populates="enrollments")
    course = relationship("Course", back_populates="enrollments")

    @property
    def grade_point(self):
        return GRADE_POINTS.get(self.grade, None)