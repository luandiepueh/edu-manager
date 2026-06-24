from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from ..models import StudentClass, Grade

student_bp = Blueprint('student', __name__)


def student_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.role != 'student':
            flash('Trang này chỉ dành cho học viên.', 'danger')
            return redirect(url_for('auth.index'))
        return f(*args, **kwargs)
    return login_required(decorated)


@student_bp.route('/')
@student_required
def dashboard():
    enrollments = StudentClass.query.filter_by(student_id=current_user.id).all()
    class_data = []
    for sc in enrollments:
        cls = sc.classroom
        grades = Grade.query.filter_by(student_id=current_user.id, class_id=cls.id).all()
        class_data.append({'classroom': cls, 'grades': grades})
    return render_template('student/dashboard.html', class_data=class_data)
