# 用户管理模块路由
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import User
from app import db

# 创建蓝图
user_bp = Blueprint('user', __name__)

# 用户列表路由
@user_bp.route('/list')
@login_required
def list_users():
    # 检查是否为管理员
    if current_user.user_type != 'admin':
        flash('只有管理员可以查看用户列表')
        return redirect(url_for('main.dashboard'))
    
    # 获取所有用户
    users = User.query.all()
    
    return render_template('user/list.html', users=users)

# 删除用户路由
@user_bp.route('/delete/<int:user_id>')
@login_required
def delete_user(user_id):
    # 检查是否为管理员
    if current_user.user_type != 'admin':
        flash('只有管理员可以删除用户')
        return redirect(url_for('main.dashboard'))
    
    # 不能删除自己
    if user_id == current_user.id:
        flash('不能删除当前登录用户')
        return redirect(url_for('user.list_users'))
    
    # 查找用户
    user = User.query.get_or_404(user_id)
    
    # 删除用户
    db.session.delete(user)
    db.session.commit()
    
    flash('用户已成功删除')
    return redirect(url_for('user.list_users'))

# 编辑用户路由
@user_bp.route('/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    # 检查是否为管理员
    if current_user.user_type != 'admin':
        flash('只有管理员可以编辑用户')
        return redirect(url_for('main.dashboard'))
    
    # 查找用户
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        # 获取表单数据
        username = request.form['username']
        user_type = request.form['user_type']
        
        # 验证用户名是否已被其他用户使用
        existing_user = User.query.filter_by(username=username).first()
        if existing_user and existing_user.id != user_id:
            flash('用户名已被使用')
            return redirect(url_for('user.edit_user', user_id=user_id))
        
        # 更新用户信息
        user.username = username
        user.user_type = user_type
        
        # 如果提供了新密码
        if request.form['password']:
            user.password = request.form['password']
        
        db.session.commit()
        flash('用户信息已更新')
        return redirect(url_for('user.list_users'))
    
    return render_template('user/edit.html', user=user)

# 修改密码路由
@user_bp.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        # 获取表单数据
        old_password = request.form['old_password']
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']
        
        # 验证当前密码是否正确
        if current_user.password != old_password:
            flash('当前密码错误', 'danger')
            return redirect(url_for('user.change_password'))
        
        # 验证新密码和确认密码是否一致
        if new_password != confirm_password:
            flash('新密码和确认密码不一致', 'danger')
            return redirect(url_for('user.change_password'))
        
        # 更新密码（不需要加密）
        current_user.password = new_password
        db.session.commit()
        
        flash('密码修改成功', 'success')
        return redirect(url_for('main.dashboard'))
    
    return render_template('user/change_password.html')
