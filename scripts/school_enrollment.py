
from sqlalchemy import Column, ForeignKey, Integer, String, Table, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

engine = create_engine("sqlite:///:memory:", echo=False)


class Base(DeclarativeBase):
    pass

# === Association table ===
student_courses = Table(
     "student_courses",
     Base.metadata,
     Column("student_id", Integer, ForeignKey("students.id"), primary_key=True),
     Column("course_id",  Integer, ForeignKey("courses.id"),  primary_key=True),
)

# === models ===
class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    teachers: Mapped[list["Teacher"]] = relationship(back_populates="department")

    def __repr__(self) -> str:
        return f"Department(id={self.id}, name='{self.name}')"


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"), nullable=False)

    department: Mapped["Department"] = relationship(back_populates="teachers")
    courses: Mapped[list["Course"]] = relationship(back_populates="teacher")

    def __repr__(self) -> str:
        return f"Teacher(id={self.id}, name='{self.name}', department_id={self.department_id})"


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False)

    teacher: Mapped["Teacher"] = relationship(back_populates="courses")
    students: Mapped[list["Student"]] = relationship(
        secondary=student_courses,
        back_populates="courses",
    )

    def __repr__(self) -> str:
        return f"Course(id={self.id}, title='{self.title}', teacher_id={self.teacher_id})"


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)

    courses: Mapped[list["Course"]] = relationship(
        secondary=student_courses,
        back_populates="students",
    )

    def __repr__(self) -> str:
        return f"Student(id={self.id}, name='{self.name}', email='{self.email}')"


# === Test block ===
if __name__ == "__main__":
    Base.metadata.drop_all(engine) # start fresh each time during development
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        # ── Seed: 2+ departments, 4+ teachers, 5+ courses ────────────────────
        cs   = Department(name="Computer Science")
        math = Department(name="Mathematics")
        session.add_all([cs, math])
        session.flush()

        t1 = Teacher(name="Dr. Alice Park",   department_id=cs.id)
        t2 = Teacher(name="Prof. Bob Chen",   department_id=cs.id)
        t3 = Teacher(name="Dr. Carol White",  department_id=math.id)
        t4 = Teacher(name="Prof. Dan Rivera", department_id=math.id)
        session.add_all([t1, t2, t3, t4])
        session.flush()

        c1 = Course(title="Intro to Python", teacher_id=t1.id)
        c2 = Course(title="Data Structures",  teacher_id=t1.id)
        c3 = Course(title="Web Development",  teacher_id=t2.id)
        c4 = Course(title="Calculus I",       teacher_id=t3.id)
        c5 = Course(title="Linear Algebra",   teacher_id=t4.id)
        session.add_all([c1, c2, c3, c4, c5])
        session.flush()

        # ── Seed: 6+ students with various enrollments ───────────────────────
        s1 = Student(name="Zoe Adams",   email="zoe@school.edu")
        s2 = Student(name="Raj Patel",   email="raj@school.edu")
        s3 = Student(name="Nina Brown",  email="nina@school.edu")
        s4 = Student(name="Marco Diaz",  email="marco@school.edu")
        s5 = Student(name="Yuki Tanaka", email="yuki@school.edu")
        s6 = Student(name="Olu Okafor",  email="olu@school.edu")
        session.add_all([s1, s2, s3, s4, s5, s6])
        session.flush()

        enrollments = [
            (s1, [c1, c2]),
            (s2, [c1, c3, c4]),
            (s3, [c2, c4]),
            (s4, [c1, c5]),
            (s5, [c1, c3]),
            (s6, [c3, c5]),
        ]
        
        for student, courses in enrollments:
            student.courses.extend(courses) # use extend to add multiple items at once
        
        session.commit()

# === queries ===
    print("=== Departments and Teachers ===")
    with Session(engine) as session:
        departments = session.query(Department).all()
        for department in departments:
            teacher_names = [t.name for t in department.teachers]
            print(f"Department: {department.name}, Teachers: {', '.join(teacher_names)}")


    print("\n=== Teachers and Their Courses ===")

    with Session(engine) as session:
        teachers = session.query(Teacher).all()
        for teacher in teachers:
            course_titles = [c.title for c in teacher.courses]
            print(f"Teacher: {teacher.name}, Courses: {', '.join(course_titles)}")


    print("\n=== Courses and Enrolled Students ===")
    with Session(engine) as session:
        courses = session.query(Course).all()
        for course in courses:
            student_names = [s.name for s in course.students]
            print(f"Course: {course.title}, Students: {', '.join(student_names)}")


    print("\n=== Students and Their Courses ===")
    with Session(engine) as session:
        students = session.query(Student).all()
        for student in students:
            course_titles = [c.title for c in student.courses]
            print(f"Student: {student.name}, Courses: {', '.join(course_titles)}")


    print("\n=== Courses With More Than 3 Students ===")
    with Session(engine) as session:
        courses = session.query(Course).all()
        for course in courses:
            if len(course.students) > 3:
                student_names = [s.name for s in course.students]
                print(f"Course: {course.title}, Students: {', '.join(student_names)}")
