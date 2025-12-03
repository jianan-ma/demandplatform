# 认证模块路由
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import User
from app import db

# 创建蓝图
auth_bp = Blueprint('auth', __name__)

# 登录路由
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # 查询用户（根据需求不加密密码）
        user = User.query.filter_by(username=username, password=password).first()
        
        if user:
            login_user(user)
            return redirect(url_for('main.dashboard'))
        else:
            flash('用户名或密码错误')
    
    return render_template('auth/login.html')

# 注册路由（仅供管理员使用）
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # 只有管理员可以访问注册页面
    if current_user.is_authenticated and current_user.user_type != 'admin':
        flash('只有管理员可以创建新用户')
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        # 检查是否有管理员权限
        if not (current_user.is_authenticated and current_user.user_type == 'admin'):
            flash('只有管理员可以创建新用户')
            return redirect(url_for('auth.login'))
        
        username = request.form['username']
        password = request.form['password']
        user_type = request.form['user_type']
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            flash('用户名已存在')
            return redirect(url_for('auth.register'))
        
        # 创建新用户
        new_user = User(username=username, password=password, user_type=user_type)
        db.session.add(new_user)
        db.session.commit()
        
        flash('用户创建成功')
        return redirect(url_for('auth.register'))
    
    return render_template('auth/register.html')

# 登出路由
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

# 权限控制装饰器
def role_required(role):
    def decorator(f):
        @login_required
        def decorated_function(*args, **kwargs):
            if current_user.user_type != role and current_user.user_type != 'admin':
                flash('您没有权限访问此页面')
                return redirect(url_for('main.dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator
