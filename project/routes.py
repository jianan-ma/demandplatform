# 项目模块路由
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import Project, Demand, User
from app import db
from auth.routes import role_required

# 创建蓝图
project_bp = Blueprint('project', __name__)

# 创建项目路由
@project_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    # 只有需求提交者和管理员可以创建项目
    if current_user.user_type not in ['requester', 'admin']:
        flash('您没有权限创建项目')
        return redirect(url_for('main.dashboard'))
    
    # 获取所有开发者列表
    developers = User.query.filter_by(user_type='developer').all()
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        responsible_person = request.form.get('responsible_person')
        
        # 检查项目名是否已存在（针对同一创建者）
        existing_project = Project.query.filter_by(name=name, created_by=current_user.id).first()
        if existing_project:
            flash('您已创建过同名项目')
            return redirect(url_for('project.create'))
        
        # 创建新项目，包含负责人信息
        new_project = Project(
            name=name, 
            description=description, 
            created_by=current_user.id,
            responsible_person=int(responsible_person) if responsible_person else None
        )
        db.session.add(new_project)
        db.session.commit()
        flash('项目创建成功')
        return redirect(url_for('project.detail', project_id=new_project.id))
    
    return render_template('project/create.html', developers=developers)

# 项目列表路由
@project_bp.route('/list')
@login_required
def list():
    # 管理员可以看到所有项目，其他人只能看到自己创建的项目
    if current_user.user_type == 'admin':
        projects = Project.query.all()
    else:
        projects = Project.query.filter_by(created_by=current_user.id).all()
    
    return render_template('project/list.html', projects=projects)

# 项目详情路由
@project_bp.route('/<int:project_id>')
@login_required
def detail(project_id):
    project = Project.query.get_or_404(project_id)
    
    # 检查权限：管理员可以查看所有项目，其他人只能查看自己创建的项目或分配给自己的需求所在的项目
    if current_user.user_type == 'admin':
        # 管理员可以看到所有
        pass
    elif current_user.user_type == 'requester' and project.created_by != current_user.id:
        flash('您没有权限查看此项目')
        return redirect(url_for('project.list'))
    elif current_user.user_type == 'developer':
        # 开发者可以查看所有项目
        pass
    
    # 获取项目下的所有需求
    demands = Demand.query.filter_by(project_id=project_id).all()
    
    # 获取所有开发者（用于分配需求）
    developers = User.query.filter_by(user_type='developer').all()
    
    return render_template('project/detail.html', project=project, demands=demands, developers=developers)

# 分配功能已移除
