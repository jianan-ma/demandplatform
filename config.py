# 应用配置文件
import os

class Config:
    # 应用密钥
    SECRET_KEY = 'your-secret-key-change-in-production'
    
    # 数据库配置 - MySQL
    DB_HOST = '127.0.0.1'
    DB_PORT = '3306'
    DB_USER = 'root'
    DB_PASSWORD = '123456'
    DB_NAME = 'platform'
    SQLALCHEMY_DATABASE_URI = f'mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 文件上传配置
    # 使用绝对路径并基于static目录
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
    # 允许的图片扩展名
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    # 允许的文档扩展名
    ALLOWED_DOC_EXTENSIONS = {'doc', 'docx', 'txt', 'xls', 'xlsx', 'pdf'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # 创建上传目录
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
