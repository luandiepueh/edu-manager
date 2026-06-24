"""
Chạy lần đầu để tạo dữ liệu demo:
  python seed.py
"""
from app import create_app, db
from app.models import User, Classroom, TeacherClass, StudentClass, Grade

app = create_app()

STUDENTS = [
    # (name, email, code, phone, birthdate, color, class_index)
    ('Nguyễn Văn An',    'hv001@edu.vn', 'HV001', '0912 345 678', '15/03/2000', '#1D9E75', 0),
    ('Trần Thị Bình',    'hv002@edu.vn', 'HV002', '0987 654 321', '22/07/2001', '#185FA5', 0),
    ('Lê Minh Châu',     'hv003@edu.vn', 'HV003', '0901 111 222', '08/11/1999', '#534AB7', 0),
    ('Phạm Thị Dung',    'hv004@edu.vn', 'HV004', '0933 444 555', '30/05/2002', '#BA7517', 0),
    ('Hoàng Văn Em',     'hv005@edu.vn', 'HV005', '0944 666 777', '12/01/2000', '#993C1D', 1),
    ('Vũ Thị Phương',    'hv006@edu.vn', 'HV006', '0955 888 999', '05/09/2001', '#1D9E75', 1),
    ('Đặng Minh Quân',   'hv007@edu.vn', 'HV007', '0966 000 111', '18/04/2000', '#0F6E56', 1),
    ('Ngô Thị Hương',    'hv008@edu.vn', 'HV008', '0977 222 333', '25/12/2001', '#534AB7', 2),
    ('Bùi Văn Khoa',     'hv009@edu.vn', 'HV009', '0988 444 555', '07/06/2000', '#BA7517', 2),
    ('Đinh Thị Lan',     'hv010@edu.vn', 'HV010', '0999 666 777', '14/08/2002', '#185FA5', 2),
]

GRADES = [
    # (cd1, cd2, thuc_hanh, tieu_luan)  — theo thứ tự STUDENTS
    (9.0, 9.5, 8.8, 8.5),
    (8.0, 7.8, 8.1, 8.2),
    (7.0, 7.5, 7.0, 7.5),
    (6.1, 5.8, 6.0, 6.2),
    (7.8, 8.2, 7.5, 8.0),
    (8.5, 9.0, 8.8, 9.2),
    (5.5, 6.0, 5.8, 4.2),
    (9.0, 8.5, 9.2, 8.8),
    (6.5, 7.0, 6.8, 7.2),
    (4.5, 5.0, 4.8, 3.9),
]

with app.app_context():
    db.drop_all()
    db.create_all()

    # Admin
    admin = User(name='Quản trị viên', email='admin@edu.vn', role='admin', avatar_color='#0F2952')
    admin.set_password('admin123')
    db.session.add(admin)

    # Classes
    classes = [
        Classroom(name='Lớp A1', course_name='Quản trị kinh doanh', status='active', progress=72, year='K2024'),
        Classroom(name='Lớp B2', course_name='Kế toán tài chính',   status='active', progress=55, year='K2024'),
        Classroom(name='Lớp C3', course_name='Marketing',            status='finished', progress=100, year='K2023'),
    ]
    for c in classes:
        db.session.add(c)
    db.session.flush()

    # Teachers
    teachers_data = [
        ('Nguyễn Thị Hoa', 'hoa.nguyen@edu.vn', 0),
        ('Trần Văn Minh',  'minh.tran@edu.vn',  1),
        ('Lê Thị Lan',     'lan.le@edu.vn',      2),
    ]
    teachers = []
    for name, email, cls_idx in teachers_data:
        t = User(name=name, email=email, role='teacher', avatar_color='#185FA5')
        t.set_password('teacher123')
        db.session.add(t)
        db.session.flush()
        db.session.add(TeacherClass(teacher_id=t.id, class_id=classes[cls_idx].id))
        teachers.append(t)

    # Students
    students = []
    for name, email, code, phone, bday, color, cls_idx in STUDENTS:
        s = User(name=name, email=email, role='student',
                 student_code=code, phone=phone, birthdate=bday, avatar_color=color)
        s.set_password('student123')
        db.session.add(s)
        db.session.flush()
        db.session.add(StudentClass(student_id=s.id, class_id=classes[cls_idx].id))
        students.append(s)

    # Grades (Kỳ 1 – 2024)
    for idx, (cd1, cd2, th, tl) in enumerate(GRADES):
        s = students[idx]
        cls_idx = STUDENTS[idx][6]
        g = Grade(
            student_id=s.id,
            class_id=classes[cls_idx].id,
            semester='Kỳ 1 – 2024',
            chuyen_de_1=cd1, chuyen_de_2=cd2,
            thuc_hanh=th, tieu_luan=tl,
            updated_by=teachers[cls_idx].id
        )
        db.session.add(g)

    db.session.commit()

print("Seed hoan tat!")
print()
print("Tài khoản demo:")
print("  Admin   : admin@edu.vn          / admin123")
print("  GV lớp A1: hoa.nguyen@edu.vn   / teacher123")
print("  GV lớp B2: minh.tran@edu.vn    / teacher123")
print("  GV lớp C3: lan.le@edu.vn       / teacher123")
print("  HV (A1) : hv001@edu.vn          / student123")
print("  HV (B2) : hv005@edu.vn          / student123")
print("  HV (C3) : hv008@edu.vn          / student123")
