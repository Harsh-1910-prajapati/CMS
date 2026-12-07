"""Application configuration for the College Management System."""
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


class Config:
    SECRET_KEY = os.environ.get('CMS_SECRET_KEY', 'cms-dev-secret-key-change-before-production-8f3a2c1d')
    PERMANENT_SESSION_LIFETIME = 8 * 60 * 60  # 8 hours

    MYSQL_HOST = os.environ.get('CMS_DB_HOST', '127.0.0.1')
    MYSQL_PORT = int(os.environ.get('CMS_DB_PORT', '3306'))
    MYSQL_USER = os.environ.get('CMS_DB_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('CMS_DB_PASSWORD', '')
    MYSQL_DATABASE = os.environ.get('CMS_DB_NAME', 'college_erp')
    MYSQL_POOL_SIZE = 5
    MYSQL_CHARSET = 'utf8mb4'

    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    PHOTO_FOLDER = os.path.join(UPLOAD_FOLDER, 'photos')
    ATTACHMENT_FOLDER = os.path.join(UPLOAD_FOLDER, 'attachments')
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB

    PAGE_SIZE = 12

    @staticmethod
    def init_app(app):
        for folder in (Config.UPLOAD_FOLDER, Config.PHOTO_FOLDER, Config.ATTACHMENT_FOLDER):
            os.makedirs(folder, exist_ok=True)
