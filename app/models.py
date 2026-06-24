from . import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200))
    role = db.Column(db.String(20), nullable=False)  # admin, teacher, student
    student_code = db.Column(db.String(20))
    phone = db.Column(db.String(20))
    birthdate = db.Column(db.String(20))
    avatar_color = db.Column(db.String(20), default='#1D9E75')
    is_active_account = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    teaching_classes = db.relationship('TeacherClass', backref='teacher', lazy=True, foreign_keys='TeacherClass.teacher_id')
    enrolled_classes = db.relationship('StudentClass', backref='student', lazy=True, foreign_keys='StudentClass.student_id')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def initials(self):
        parts = self.name.strip().split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return self.name[:2].upper()


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Classroom(db.Model):
    __tablename__ = 'classroom'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    course_name = db.Column(db.String(100))
    status = db.Column(db.String(20), default='active')  # active, finished
    progress = db.Column(db.Integer, default=0)
    year = db.Column(db.String(20))

    teacher_assignments = db.relationship('TeacherClass', backref='classroom', lazy=True)
    student_enrollments = db.relationship('StudentClass', backref='classroom', lazy=True)
    grades = db.relationship('Grade', backref='classroom', lazy=True, foreign_keys='Grade.class_id')

    @property
    def student_count(self):
        return len(self.student_enrollments)

    @property
    def average_score(self):
        avgs = [g.average for g in self.grades if g.average is not None]
        return round(sum(avgs) / len(avgs), 1) if avgs else None

    @property
    def pass_rate(self):
        avgs = [g.average for g in self.grades if g.average is not None]
        if not avgs:
            return None
        passed = sum(1 for a in avgs if a >= 5)
        return round(passed / len(avgs) * 100)

    @property
    def status_label(self):
        return 'Đang học' if self.status == 'active' else 'Kết thúc'

    @property
    def status_class(self):
        return 'gioi' if self.status == 'active' else 'tb'


class TeacherClass(db.Model):
    __tablename__ = 'teacher_class'
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classroom.id'), nullable=False)


class StudentClass(db.Model):
    __tablename__ = 'student_class'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classroom.id'), nullable=False)


class Grade(db.Model):
    __tablename__ = 'grade'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classroom.id'), nullable=False)
    semester = db.Column(db.String(20), default='Kỳ 1 – 2024')
    chuyen_de_1 = db.Column(db.Float)
    chuyen_de_2 = db.Column(db.Float)
    thuc_hanh = db.Column(db.Float)
    tieu_luan = db.Column(db.Float)
    updated_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship('User', foreign_keys=[student_id], backref='grades')
    updater = db.relationship('User', foreign_keys=[updated_by])

    @property
    def average(self):
        scores = [s for s in [self.chuyen_de_1, self.chuyen_de_2, self.thuc_hanh, self.tieu_luan] if s is not None]
        return round(sum(scores) / len(scores), 1) if scores else None

    @property
    def xep_loai(self):
        avg = self.average
        if avg is None:
            return ('—', '')
        if avg >= 9.0:
            return ('Xuất sắc', 'gioi')
        if avg >= 8.0:
            return ('Giỏi', 'gioi')
        if avg >= 7.0:
            return ('Khá', 'kha')
        if avg >= 5.0:
            return ('Trung bình', 'tb')
        return ('Yếu', 'yeu')

    @property
    def score_class(self):
        avg = self.average
        if avg is None:
            return ''
        if avg >= 8.0:
            return 'a'
        if avg >= 7.0:
            return 'b'
        if avg >= 5.0:
            return 'c'
        return 'f'
