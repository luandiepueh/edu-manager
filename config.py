import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'edu-demo-secret-2024-change-in-prod')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///edumanager.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
