from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from ..models import db, Classroom, TeacherClass, StudentClass, Grade
from datetime import datetime

teacher_bp = Blueprint('teacher', __name__)

SEMESTERS = ['Kỳ 1 – 2024', 'Kỳ 2 – 2024']


def teacher_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.role not in ('teacher', 'admin'):
            flash('Bạn không có quyền truy cập trang này.', 'danger')
            return redirect(url_for('auth.index'))
        return f(*args, **kwargs)
    return login_required(decorated)


@teacher_bp.route('/')
@teacher_required
def dashboard():
    assignments = TeacherClass.query.filter_by(teacher_id=current_user.id).all()
    class_data = []
    for tc in assignments:
        cls = tc.classroom
        class_data.append({'classroom': cls})
    return render_template('teacher/dashboard.html', class_data=class_data)


@teacher_bp.route('/grades/<int:class_id>', methods=['GET', 'POST'])
@teacher_required
def grades(class_id):
    tc = TeacherClass.query.filter_by(teacher_id=current_user.id, class_id=class_id).first()
    if not tc and current_user.role != 'admin':
        flash('Bạn không được phân công lớp này.', 'danger')
        return redirect(url_for('teacher.dashboard'))

    classroom = Classroom.query.get_or_404(class_id)
    semester = request.args.get('semester', SEMESTERS[0])
    enrollments = StudentClass.query.filter_by(class_id=class_id).all()

    if request.method == 'POST':
        semester = request.form.get('semester', SEMESTERS[0])
        for sc in enrollments:
            sid = sc.student_id

            def _val(field):
                v = request.form.get(f'grade_{sid}_{field}', '').strip()
                return float(v) if v else None

            grade = Grade.query.filter_by(student_id=sid, class_id=class_id, semester=semester).first()
            if not grade:
                grade = Grade(student_id=sid, class_id=class_id, semester=semester)
                db.session.add(grade)

            grade.chuyen_de_1 = _val('chuyen_de_1')
            grade.chuyen_de_2 = _val('chuyen_de_2')
            grade.thuc_hanh = _val('thuc_hanh')
            grade.tieu_luan = _val('tieu_luan')
            grade.updated_by = current_user.id
            grade.updated_at = datetime.utcnow()

        db.session.commit()
        flash('Đã lưu điểm thành công!', 'success')
        return redirect(url_for('teacher.grades', class_id=class_id, semester=semester))

    grade_map = {g.student_id: g for g in Grade.query.filter_by(class_id=class_id, semester=semester).all()}

    return render_template('teacher/grades.html',
                           classroom=classroom,
                           enrollments=enrollments,
                           grade_map=grade_map,
                           semester=semester,
                           semesters=SEMESTERS)
