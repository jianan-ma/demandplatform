from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from app import db
from models import Demand, Report, Evaluation
import datetime

# 创建蓝图
report_bp = Blueprint('report', __name__)

# 允许上传的图片扩展名
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

# 开发者报告进度
def create_report():
    # 检查用户权限
    if current_user.user_type != 'developer':
        flash('您没有权限报告进度')
        return redirect(url_for('main.dashboard'))
    
    # 获取可选的需求ID
    demand_id = request.args.get('demand_id')
    
    # 获取所有需求列表
    demands = Demand.query.all()
    
    if request.method == 'POST':
        # 获取表单数据
        selected_demand_id = request.form.get('demand_id')
        progress = request.form.get('progress')
        description = request.form.get('description')
        status = request.form.get('status')
        
        # 表单验证
        if not selected_demand_id or not progress or not status:
            flash('请填写所有必填字段')
            return redirect(request.url)
        
        # 验证进度值
        try:
            progress_value = int(progress)
            if progress_value < 0 or progress_value > 100:
                flash('进度值必须在0到100之间')
                return redirect(request.url)
        except ValueError:
            flash('进度值必须是数字')
            return redirect(request.url)
        
        # 检查需求是否存在
        demand = Demand.query.get(selected_demand_id)
        if not demand:
            flash('需求不存在')
            return redirect(request.url)
        
        # 检查需求是否已被废除
        if hasattr(demand, 'status') and demand.status == 'abolished':
            flash('该需求已被废除，无法报告进度')
            return redirect(request.url)
        
        # 所有开发者都可以报告任何活跃的需求
        
        # 处理图片上传
        image_path = None
        if 'image' in request.files and request.files['image'].filename != '':
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # 生成唯一文件名
                timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
                filename = f"{timestamp}_{filename}"
                # 确保上传目录存在
                upload_dir = current_app.config['UPLOAD_FOLDER']
                if not os.path.exists(upload_dir):
                    os.makedirs(upload_dir)
                file_path = os.path.join(upload_dir, filename)
                file.save(file_path)
                # 保存文件名供模板使用
                image_path = filename
            else:
                flash('不支持的图片格式，请上传PNG、JPG、JPEG或GIF格式的图片')
                return redirect(request.url)
        
        # 创建进度报告
        new_report = Report(
            progress=progress_value,
            description=description,
            status=status,
            image_path=image_path,
            reported_by=current_user.id,
            demand_id=selected_demand_id
        )
        
        try:
            db.session.add(new_report)
            db.session.commit()
            flash('进度报告提交成功')
            return redirect(url_for('demand.detail', demand_id=selected_demand_id))
        except Exception as e:
            db.session.rollback()
            flash('提交进度报告失败，请重试')
            return redirect(request.url)
    
    return render_template('report/create.html', demands=demands, selected_demand_id=demand_id)

# 需求提交者评价
def evaluate_demand():
    # 检查用户权限
    if current_user.user_type not in ['requester', 'admin']:
        flash('您没有权限评价需求')
        return redirect(url_for('main.dashboard'))
    
    # 获取需求ID
    demand_id = request.args.get('demand_id')
    if not demand_id:
        flash('请提供需求ID')
        return redirect(url_for('demand.list'))
    
    # 检查需求是否存在
    demand = Demand.query.get(demand_id)
    if not demand:
        flash('需求不存在')
        return redirect(url_for('demand.list'))
    
    # 检查是否有权限评价该需求
    if current_user.user_type != 'admin' and demand.created_by != current_user.id:
        flash('您没有权限评价该需求')
        return redirect(url_for('main.dashboard'))
    
    # 检查该需求是否已有评价
    existing_evaluation = Evaluation.query.join(Report).filter(Report.demand_id == demand_id).first()
    if existing_evaluation:
        flash('该需求已评价')
        return redirect(url_for('demand.detail', demand_id=demand_id))
    
    # 检查需求是否有完成的报告
    latest_report = Report.query.filter_by(demand_id=demand_id).order_by(Report.reported_at.desc()).first()
    if not latest_report or latest_report.status != 'completed':
        flash('只有已完成的需求才能评价')
        return redirect(url_for('demand.detail', demand_id=demand_id))
    
    if request.method == 'POST':
        # 获取表单数据
        completion_status = request.form.get('completion_status')
        feedback = request.form.get('feedback')
        
        # 表单验证
        if not completion_status:
            flash('请确认完成度')
            return redirect(request.url)
        
        # 创建评价
        new_evaluation = Evaluation(
            completion_status=completion_status,
            evaluated_by=current_user.id,
            report_id=latest_report.id
        )
        
        try:
            db.session.add(new_evaluation)
            db.session.commit()
            flash('评价提交成功')
            return redirect(url_for('demand.detail', demand_id=demand_id))
        except Exception as e:
            db.session.rollback()
            flash('提交评价失败，请重试')
            return redirect(request.url)
    
    return render_template('report/evaluate.html', demand=demand, latest_report=latest_report)

# 注册路由
report_bp.add_url_rule('/create', 'create', create_report, methods=['GET', 'POST'])
report_bp.add_url_rule('/evaluate', 'evaluate', evaluate_demand, methods=['GET', 'POST'])

# 将报告相关的路由添加登录保护
report_bp.before_request(lambda: login_required(lambda: None)())
