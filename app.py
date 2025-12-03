# 应用主入口
from flask import Flask, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config
import os

# 初始化数据库
db = SQLAlchemy()

# 初始化登录管理器
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = '请先登录'

# 创建应用函数
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    
    # 注册蓝图
    from auth.routes import auth_bp
    from main.routes import main_bp
    from project.routes import project_bp
    from demand.routes import demand_bp
    from report.routes import report_bp
    from user.routes import user_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(project_bp, url_prefix='/projects')
    app.register_blueprint(demand_bp, url_prefix='/demands')
    app.register_blueprint(report_bp, url_prefix='/reports')
    app.register_blueprint(user_bp, url_prefix='/user')
    
    # 移除与main_bp冲突的首页路由，让main_bp处理根路径
    # 这样登录后会直接跳转到相应的仪表盘
    pass
    
    # 404错误处理
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('404.html'), 404
    
    # 500错误处理
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('500.html'), 500
    
    return app

if __name__ == '__main__':
    # 创建数据库表
    from models import *
    
    app = create_app()
    with app.app_context():
        db.create_all()
    
    # 启动应用，绑定到所有网络接口，允许通过IPv4地址访问
    app.run(debug=True, host='0.0.0.0')
