import os
from waitress import serve
from app import create_app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5022))
    host = '0.0.0.0'
    print(f"EduManager dang chay tai http://{host}:{port}")
    serve(app, host=host, port=port, threads=4)
