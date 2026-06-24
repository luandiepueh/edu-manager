# EduManager – CLAUDE.md

## Tổng quan dự án
Website quản lý học viên cho trung tâm đào tạo. 3 role: Admin, Teacher, Student.
Tech stack: Flask + SQLAlchemy + Flask-Login + Waitress + PostgreSQL (Supabase).

## Deploy
- **Production URL**: https://edu-manager-69jm.onrender.com
- **Hosting**: Render.com (free tier, Python web service)
- **Database**: Supabase PostgreSQL (persistent, không mất khi restart)
- **Repo GitHub**: https://github.com/luandiepueh/edu-manager

## Quy trình cập nhật code
Sửa code trong VSCode → commit → push là Render tự deploy (~2 phút):
```
git add .
git commit -m "mô tả thay đổi"
git push
```
Không cần làm gì thêm. Render tự detect push và redeploy.

## Tài khoản demo
| Role    | Email                  | Password    |
|---------|------------------------|-------------|
| Admin   | admin@edu.vn           | admin123    |
| Teacher | hoa.nguyen@edu.vn      | teacher123  |
| Student | hv001@edu.vn           | student123  |

## Biến môi trường trên Render
- `SECRET_KEY`: tự generate (đã set)
- `DATABASE_URL`: connection string Supabase PostgreSQL (đã set)

## Cấu trúc project
```
app/
  __init__.py       # App factory, đăng ký blueprints
  models.py         # User, Classroom, TeacherClass, StudentClass, Grade
  routes/
    auth.py         # Login, logout, redirect by role
    admin.py        # Dashboard, CRUD students/classes/users
    teacher.py      # Xem lớp được giao, nhập điểm
    student.py      # Xem bảng điểm cá nhân
  static/style.css  # Design system, CSS custom properties
  templates/        # Jinja2 templates (base.html + per-role)
config.py           # Đọc SECRET_KEY và DATABASE_URL từ env
seed.py             # Tạo dữ liệu demo (chỉ chạy nếu DB trống)
wsgi.py             # Entry point, Waitress server port 5022
requirements.txt    # Flask, SQLAlchemy, Login, Waitress, psycopg2-binary
render.yaml         # Cấu hình Render deploy
```

## Chạy local
```
# Lần đầu
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed.py

# Chạy server
python run.py   (port 5022)
```

## Lưu ý
- Local dùng SQLite (instance/edumanager.db), production dùng Supabase PostgreSQL
- Render free tier: cold start ~1 phút nếu không có traffic 15 phút
- seed.py tự bỏ qua nếu DB đã có dữ liệu (không xóa data thật)
- Port local: 5022 (tránh xung đột với dự án quỹ đóng gói exe)
