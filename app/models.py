from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Enum, Text
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import enum

Base = declarative_base()

class Role(enum.Enum):
    STUDENT = "student"
    LECTURER = "lecturer"
    FINANCE = "finance"
    ADMIN = "admin"
    PARENT = "parent"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(Role), nullable=False)
    full_name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)

    # Relationships
    student_profile = relationship("Student", back_populates="user", uselist=False)
    lecturer_profile = relationship("Lecturer", back_populates="user", uselist=False)
    parent_profile = relationship("Parent", back_populates="user", uselist=False)

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    registration_no = Column(String, unique=True)
    programme = Column(String)          # e.g. "BSc. Nursing"
    year_of_study = Column(Integer)     # e.g. 2
    academic_average = Column(Float)    # e.g. 82.0
    attendance_percent = Column(Float)  # e.g. 91.0
    fees_balance = Column(Float)        # e.g. 860000

    user = relationship("User", back_populates="student_profile")
    results = relationship("Result", back_populates="student")
    invoices = relationship("Invoice", back_populates="student")

class Lecturer(Base):
    __tablename__ = "lecturers"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    department = Column(String)

    user = relationship("User", back_populates="lecturer_profile")
    courses = relationship("Course", back_populates="lecturer")

class Parent(Base):
    __tablename__ = "parents"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    linked_student_id = Column(Integer, ForeignKey("students.id"))

    user = relationship("User", back_populates="parent_profile")
    linked_student = relationship("Student")

class Course(Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True)          # e.g. "CSC 302"
    title = Column(String)                      # e.g. "Secure systems"
    lecturer_id = Column(Integer, ForeignKey("lecturers.id"))
    attendance_percent = Column(Float)

    lecturer = relationship("Lecturer", back_populates="courses")
    results = relationship("Result", back_populates="course")

class Result(Base):
    __tablename__ = "results"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    course_id = Column(Integer, ForeignKey("courses.id"))
    score = Column(Float)
    grade = Column(String)                      # e.g. "A", "B+"
    published = Column(Boolean, default=False)

    student = relationship("Student", back_populates="results")
    course = relationship("Course", back_populates="results")

class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    amount = Column(Float)
    balance = Column(Float)
    due_date = Column(DateTime)
    status = Column(String, default="active")

    student = relationship("Student", back_populates="invoices")

class Announcement(Base):
    __tablename__ = "announcements"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    body = Column(Text)
    target_role = Column(Enum(Role), nullable=True)  # None = all roles
    created_at = Column(DateTime, default=datetime.utcnow)