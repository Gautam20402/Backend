from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import sessionmaker, declarative_base, Session


DATABASE_URL = "sqlite:///./students.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True)
    is_deleted = Column(Boolean, default=False)


Base.metadata.create_all(bind=engine)


app = FastAPI()

# DB Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# CREATE
@app.post("/students")
def create_user(name: str, email: str, db: Session = Depends(get_db)):
    student = Student(name=name, email=email)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student

# READ ALL (only active students)
@app.get("/students")
def get_users(db: Session = Depends(get_db)):
    return db.query(Student).filter(Student.is_deleted == False).all()

# READ ONE
@app.get("/students/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(
        Student.id == user_id,
        Student.is_deleted == False
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return student

# UPDATE
@app.put("/students/{user_id}")
def update_user(user_id: int, name: str, email: str, db: Session = Depends(get_db)):
    student = db.query(Student).filter(
        Student.id == user_id,
        Student.is_deleted == False
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = name
    student.email = email
    db.commit()
    db.refresh(student)

    return student

# SOFT DELETE
@app.delete("/students/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(
        Student.id == user_id,
        Student.is_deleted == False
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    student.is_deleted = True  
    db.commit()

    return {"message": "Student soft deleted"}