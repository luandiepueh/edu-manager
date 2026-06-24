from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from ..models import db, User, Classroom, TeacherClass, StudentClass, Grade
from datetime import datetime

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Bạn không có quyền truy cập trang này.', 'danger')
            return redirect(url_for('auth.index'))
        return f(*args, **kwargs)
    return login_required(decorated)


@admin_bp.route('/')
@admin_required
def dashboard():
    total_students = User.query.filter_by(role='student').count()
    total_teachers = User.query.filter_by(role='teacher').count()
    total_classes = Classroom.query.count()
    active_classes = Classroom.query.filter_by(status='active').count()

    all_grades = Grade.query.all()
    averages = [g.average for g in all_grades if g.average is not None]
    overall_avg = round(sum(averages) / len(averages), 1) if averages else 0
    below_avg = sum(1 for a in averages if a < 5)

    dist = {'Xuất sắc': 0, 'Giỏi': 0, 'Khá': 0, 'Trung bình': 0, 'Yếu': 0}
    for g in all_grades:
        label = g.xep_loai[0]
        if label in dist:
            dist[label] += 1

    total_graded = sum(dist.values()) or 1
    dist_pct = {k: round(v / total_graded * 100) for k, v in dist.items()}

    recent = (db.session.query(Grade, User, Classroom)
              .join(User, Grade.student_id == User.id)
              .join(Classroom, Grade.class_id == Classroom.id)
              .order_by(Grade.updated_at.desc())
              .limit(8).all())

    return render_template('admin/dashboard.html',
                           total_students=total_students,
                           total_teachers=total_teachers,
                           total_classes=total_classes,
                           active_classes=active_classes,
                           overall_avg=overall_avg,
                           below_avg=below_avg,
                           dist_pct=dist_pct,
                           recent=recent)


@admin_bp.route('/students')
@admin_required
def students():
    class_id = request.args.get('class_id', type=int)
    status = request.args.get('status', '')
    q = request.args.get('q', '').strip()

    query = User.query.filter_by(role='student')
    if q:
        query = query.filter(User.name.ilike(f'%{q}%') | User.student_code.ilike(f'%{q}%'))

    all_students = query.order_by(User.name).all()
    classrooms = Classroom.query.order_by(Classroom.name).all()

    if class_id:
        enrolled_ids = {sc.student_id for sc in StudentClass.query.filter_by(class_id=class_id).all()}
        all_students = [s for s in all_students if s.id in enrolled_ids]

    student_data = []
    for s in all_students:
        sc = StudentClass.query.filter_by(student_id=s.id).first()
        cls = sc.classroom if sc else None
        grades = Grade.query.filter_by(student_id=s.id).all()
        avgs = [g.average for g in grades if g.average is not None]
        avg = round(sum(avgs) / len(avgs), 1) if avgs else None
        student_data.append({'user': s, 'classroom': cls, 'avg': avg})

    return render_template('admin/students.html',
                           student_data=student_data,
                           classrooms=classrooms,
                           selected_class=class_id,
                           q=q)


@admin_bp.route('/students/add', methods=['GET', 'POST'])
@admin_required
def add_student():
    classrooms = Classroom.query.order_by(Classroom.name).all()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        code = request.form.get('student_code', '').strip()
        phone = request.form.get('phone', '').strip()
        birthdate = request.form.get('birthdate', '').strip()
        class_id = request.form.get('class_id', type=int)
        password = request.form.get('password', 'student123')

        if not name or not email:
            flash('Vui lòng điền đầy đủ họ tên và email.', 'danger')
        elif User.query.filter_by(email=email).first():
            flash('Email này đã tồn tại trong hệ thống.', 'danger')
        else:
            import random
            colors = ['#1D9E75', '#185FA5', '#534AB7', '#BA7517', '#993C1D', '#0F6E56']
            user = User(name=name, email=email, role='student',
                        student_code=code, phone=phone, birthdate=birthdate,
                        avatar_color=random.choice(colors))
            user.set_password(password)
            db.session.add(user)
            db.session.flush()
            if class_id:
                db.session.add(StudentClass(student_id=user.id, class_id=class_id))
            db.session.commit()
            flash(f'Đã thêm học viên {name} thành công.', 'success')
            return redirect(url_for('admin.students'))

    return render_template('admin/student_form.html', classrooms=classrooms, student=None)


@admin_bp.route('/students/<int:student_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_student(student_id):
    student = User.query.get_or_404(student_id)
    classrooms = Classroom.query.order_by(Classroom.name).all()
    sc = StudentClass.query.filter_by(student_id=student_id).first()

    if request.method == 'POST':
        student.name = request.form.get('name', '').strip()
        student.phone = request.form.get('phone', '').strip()
        student.birthdate = request.form.get('birthdate', '').strip()
        student.student_code = request.form.get('student_code', '').strip()
        new_class_id = request.form.get('class_id', type=int)
        new_password = request.form.get('password', '').strip()

        if new_password:
            student.set_password(new_password)

        if new_class_id:
            if sc:
                sc.class_id = new_class_id
            else:
                db.session.add(StudentClass(student_id=student_id, class_id=new_class_id))
        elif sc:
            db.session.delete(sc)

        db.session.commit()
        flash(f'Đã cập nhật thông tin {student.name}.', 'success')
        return redirect(url_for('admin.students'))

    return render_template('admin/student_form.html',
                           classrooms=classrooms, student=student,
                           current_class_id=sc.class_id if sc else None)


@admin_bp.route('/classes')
@admin_required
def classes():
    classrooms = Classroom.query.order_by(Classroom.name).all()
    teachers = User.query.filter_by(role='teacher').all()
    class_data = []
    for cls in classrooms:
        tc = TeacherClass.query.filter_by(class_id=cls.id).first()
        teacher = tc.teacher if tc else None
        class_data.append({'classroom': cls, 'teacher': teacher})
    return render_template('admin/classes.html', class_data=class_data, teachers=teachers)


@admin_bp.route('/grades')
@admin_required
def grades():
    class_id = request.args.get('class_id', type=int)
    semester = request.args.get('semester', 'Kỳ 1 – 2024')
    classrooms = Classroom.query.order_by(Classroom.name).all()

    rows = []
    selected_classroom = None
    if class_id:
        selected_classroom = Classroom.query.get(class_id)
        enrollments = StudentClass.query.filter_by(class_id=class_id).all()
        grade_map = {g.student_id: g for g in Grade.query.filter_by(class_id=class_id, semester=semester).all()}
        for sc in enrollments:
            rows.append({'student': sc.student, 'grade': grade_map.get(sc.student_id)})

    semesters = ['Kỳ 1 – 2024', 'Kỳ 2 – 2024']
    return render_template('admin/grades.html',
                           classrooms=classrooms,
                           rows=rows,
                           selected_class=class_id,
                           selected_classroom=selected_classroom,
                           semester=semester,
                           semesters=semesters)


@admin_bp.route('/users')
@admin_required
def users():
    teachers = User.query.filter_by(role='teacher').order_by(User.name).all()
    teacher_data = []
    for t in teachers:
        classes = [tc.classroom.name for tc in t.teaching_classes]
        teacher_data.append({'user': t, 'classes': classes})
    return render_template('admin/users.html', teacher_data=teacher_data)


@admin_bp.route('/users/add-teacher', methods=['GET', 'POST'])
@admin_required
def add_teacher():
    classrooms = Classroom.query.order_by(Classroom.name).all()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        class_ids = request.form.getlist('class_ids', type=int)
        password = request.form.get('password', 'teacher123')

        if not name or not email:
            flash('Vui lòng điền đầy đủ thông tin.', 'danger')
        elif User.query.filter_by(email=email).first():
            flash('Email này đã tồn tại.', 'danger')
        else:
            user = User(name=name, email=email, role='teacher', avatar_color='#185FA5')
            user.set_password(password)
            db.session.add(user)
            db.session.flush()
            for cid in class_ids:
                db.session.add(TeacherClass(teacher_id=user.id, class_id=cid))
            db.session.commit()
            flash(f'Đã thêm giáo viên {name}.', 'success')
            return redirect(url_for('admin.users'))

    return render_template('admin/teacher_form.html', classrooms=classrooms)
