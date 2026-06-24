"""
Production server dùng Waitress (thay thế Flask dev server).
Chạy: python wsgi.py
"""
from waitress import serve
from app import create_app

app = create_app()

if __name__ == '__main__':
    print("EduManager dang chay tai http://localhost:5022")
    serve(app, host='0.0.0.0', port=5022, threads=4)
