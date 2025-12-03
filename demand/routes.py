from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from app import db
from models import Demand, Project, User, Report, Evaluation
import datetime

# 创建蓝图
demand_bp = Blueprint('demand', __name__)

# 允许上传的图片扩展名
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

# 允许上传的文档扩展名
def allowed_doc_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_DOC_EXTENSIONS']

# 创建需求
def create_demand():
    # 检查用户权限
    if current_user.user_type not in ['requester', 'admin']:
        flash('您没有权限创建需求')
        return redirect(url_for('main.dashboard'))
    
    # 获取可选的项目ID
    project_id = request.args.get('project_id')
    
    # 获取当前用户可创建需求的项目列表
    if current_user.user_type == 'admin':
        projects = Project.query.all()
    else:
        projects = Project.query.filter_by(created_by=current_user.id).all()
    
    if request.method == 'POST':
        # 获取表单数据
        title = request.form.get('title')
        description = request.form.get('description')
        demand_type = request.form.get('demand_type')
        selected_project_id = request.form.get('project_id')
        
        # 表单验证
        if not title or not demand_type or not selected_project_id:
            flash('请填写所有必填字段')
            return redirect(request.url)
        
        # 检查项目是否存在
        project = Project.query.get(selected_project_id)
        if not project:
            flash('项目不存在')
            return redirect(request.url)
        
        # 检查用户是否有权限在该项目创建需求
        if current_user.user_type != 'admin' and project.created_by != current_user.id:
            flash('您没有权限在该项目创建需求')
            return redirect(url_for('main.dashboard'))
        
        # 处理图片上传
        image_path = None
        if 'image' in request.files and request.files['image'].filename != '':
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # 生成唯一文件名
                timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
                filename = f"{timestamp}_{filename}"
                file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                # 确保目录存在
                if not os.path.exists(current_app.config['UPLOAD_FOLDER']):
                    os.makedirs(current_app.config['UPLOAD_FOLDER'])
                file.save(file_path)
                image_path = filename
            else:
                flash('不支持的图片格式，请上传PNG、JPG、JPEG或GIF格式的图片')
                return redirect(request.url)
        
        # 处理文档上传
        file_path = None
        if 'document' in request.files and request.files['document'].filename != '':
            file = request.files['document']
            if file and allowed_doc_file(file.filename):
                filename = secure_filename(file.filename)
                # 生成唯一文件名
                timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
                filename = f"{timestamp}_{filename}"
                file_path_save = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                # 确保目录存在
                if not os.path.exists(current_app.config['UPLOAD_FOLDER']):
                    os.makedirs(current_app.config['UPLOAD_FOLDER'])
                file.save(file_path_save)
                file_path = filename
            else:
                flash('不支持的文档格式，请上传doc、docx、txt、xls、xlsx或pdf格式的文档')
                return redirect(request.url)
        
        # 创建新需求
        new_demand = Demand(
            title=title,
            description=description,
            demand_type=demand_type,
            image_path=image_path,
            file_path=file_path,
            created_by=current_user.id,
            project_id=selected_project_id
        )
        
        try:
            db.session.add(new_demand)
            db.session.commit()
            flash('需求创建成功')
            return redirect(url_for('demand.detail', demand_id=new_demand.id))
        except Exception as e:
            db.session.rollback()
            flash('创建需求失败，请重试')
            return redirect(request.url)
    
    return render_template('demand/create.html', projects=projects, selected_project_id=project_id)

# 需求列表
def list_demands():
    # 根据用户类型获取需求列表
    if current_user.user_type == 'admin':
        # 管理员可以查看所有需求
        demands = Demand.query.all()
    elif current_user.user_type == 'requester':
        # 需求提交者只能查看自己创建的需求
        demands = Demand.query.filter_by(created_by=current_user.id).all()
    elif current_user.user_type == 'developer':
        # 开发者可以查看所有需求（因为负责人在项目层面）
        demands = Demand.query.all()
    
    return render_template('demand/list.html', demands=demands)

# 需求详情
def demand_detail(demand_id):
    demand = Demand.query.get(demand_id)
    
    if not demand:
        flash('需求不存在')
        return redirect(url_for('demand.list'))
    
    # 获取该需求的所有报告和评价
    reports = Report.query.filter_by(demand_id=demand_id).order_by(Report.reported_at.desc()).all()
    # 通过join Report来获取与需求相关的评价
    evaluation = Evaluation.query.join(Report).filter(Report.demand_id == demand_id).first()
    
    return render_template('demand/detail.html', demand=demand, reports=reports, evaluation=evaluation)

# 下载文档
def download_document(demand_id):
    demand = Demand.query.get(demand_id)
    
    if not demand or not demand.file_path:
        flash('文档不存在')
        return redirect(url_for('demand.detail', demand_id=demand_id))
    
    # 构建完整的文件路径
    full_path = os.path.join(current_app.config['UPLOAD_FOLDER'], demand.file_path)
    
    # 检查文件是否存在
    if not os.path.exists(full_path):
        flash('文档文件不存在')
        return redirect(url_for('demand.detail', demand_id=demand_id))
    
    # 发送文件给用户
    return send_from_directory(
        current_app.config['UPLOAD_FOLDER'],
        demand.file_path,
        as_attachment=True,
        download_name=demand.file_path.split('_', 1)[1] if '_' in demand.file_path else demand.file_path
    )

# 废除需求
def abolish_demand(demand_id):
    demand = Demand.query.get(demand_id)
    
    if not demand:
        flash('需求不存在')
        return redirect(url_for('demand.list'))
    
    # 检查权限：只有需求创建者可以废除需求
    if current_user.id != demand.created_by:
        flash('没有权限执行此操作')
        return redirect(url_for('demand.detail', demand_id=demand_id))
    
    # 检查需求是否已经被废除
    if hasattr(demand, 'status') and demand.status == 'abolished':
        flash('该需求已经被废除')
        return redirect(url_for('demand.detail', demand_id=demand_id))
    
    # 废除需求
    demand.status = 'abolished'
    try:
        db.session.commit()
        flash('需求已成功废除')
    except Exception as e:
        db.session.rollback()
        flash('废除需求失败，请重试')
    
    return redirect(url_for('demand.detail', demand_id=demand_id))

# 注册路由
demand_bp.add_url_rule('/create', 'create', create_demand, methods=['GET', 'POST'])
demand_bp.add_url_rule('/list', 'list', list_demands)
demand_bp.add_url_rule('/detail/<int:demand_id>', 'detail', demand_detail)
demand_bp.add_url_rule('/download/<int:demand_id>', 'download', download_document)
demand_bp.add_url_rule('/abolish/<int:demand_id>', 'abolish', abolish_demand, methods=['POST'])

# 将需求相关的路由添加登录保护
@demand_bp.before_request
def require_login():
    return login_required(lambda: None)()
