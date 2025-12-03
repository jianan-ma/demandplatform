# 主模块路由
from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from models import Project, Demand, User, Report, Evaluation
from sqlalchemy import desc

# 创建蓝图
main_bp = Blueprint('main', __name__)

# 仪表盘路由
@main_bp.route('/dashboard')
@login_required
def dashboard():
    # 根据用户类型显示不同的仪表盘内容
    if current_user.user_type == 'admin':
        # 管理员视图：显示所有用户、项目和需求
        users = User.query.all()
        projects = Project.query.all()
        demands = Demand.query.all()
        return render_template('main/admin_dashboard.html', users=users, projects=projects, demands=demands)
    
    elif current_user.user_type == 'requester':
        # 需求提交者视图：显示自己创建的项目和需求
        projects = Project.query.filter_by(created_by=current_user.id).all()
        created_demands = Demand.query.filter_by(created_by=current_user.id).all()
        return render_template('main/requester_dashboard.html', projects=projects, created_demands=created_demands)
    
    elif current_user.user_type == 'developer':
        # 开发者视图：显示分配给自己的需求
        assigned_demands = Demand.query.filter_by(assigned_to=current_user.id).all()
        # 开发者也可以看到所有项目（但只能报告自己分配的需求）
        projects = Project.query.all()
        return render_template('main/developer_dashboard.html', assigned_demands=assigned_demands, projects=projects)

# 历史记录功能
@main_bp.route('/history')
@login_required
def history():
    # 根据用户类型获取不同的历史记录
    history_records = []
    
    if current_user.user_type == 'admin':
        # 管理员可以查看所有历史记录
        # 获取所有需求创建记录
        demands = Demand.query.order_by(desc(Demand.created_at)).all()
        for demand in demands:
            history_records.append({
                'timestamp': demand.created_at,
                'type': 'demand_created',
                'description': f'创建了需求: {demand.title}',
                'user': demand.creator.username,
                'project': demand.project.name
            })
        
        # 获取所有报告记录
        reports = Report.query.order_by(desc(Report.reported_at)).all()
        for report in reports:
            history_records.append({
                'timestamp': report.reported_at,
                'type': 'report_created',
                'description': f'报告了需求进度: {report.demand.title} ({report.progress}%)',
                'user': report.creator.username,
                'project': report.demand.project.name
            })
        
        # 获取所有评价记录
        evaluations = Evaluation.query.order_by(desc(Evaluation.evaluated_at)).all()
        for evaluation in evaluations:
            status = '已完成' if evaluation.completion_status == 'completed' else '仍未完成'
            history_records.append({
                'timestamp': evaluation.evaluated_at,
                'type': 'evaluation_created',
                'description': f'评价了需求: {evaluation.report.demand.title} ({status})',
                'user': evaluation.evaluator.username,
                'project': evaluation.report.demand.project.name
            })
    
    elif current_user.user_type == 'requester':
        # 需求提交者可以查看自己创建的需求和相关报告、评价
        # 获取自己创建的需求
        user_demands = Demand.query.filter_by(created_by=current_user.id).all()
        demand_ids = [demand.id for demand in user_demands]
        
        # 添加需求创建记录
        for demand in user_demands:
            history_records.append({
                'timestamp': demand.created_at,
                'type': 'demand_created',
                'description': f'创建了需求: {demand.title}',
                'user': current_user.username,
                'project': demand.project.name
            })
        
        # 获取与这些需求相关的报告
        reports = Report.query.filter(Report.demand_id.in_(demand_ids)).order_by(desc(Report.reported_at)).all()
        for report in reports:
            history_records.append({
                'timestamp': report.reported_at,
                'type': 'report_created',
                'description': f'报告了需求进度: {report.demand.title} ({report.progress}%)',
            'user': report.creator.username,
            'project': report.demand.project.name
        })
        
        # 获取与这些需求相关的评价
        evaluations = Evaluation.query.join(Report).filter(Report.demand_id.in_(demand_ids)).order_by(desc(Evaluation.evaluated_at)).all()
        for evaluation in evaluations:
            status = '已完成' if evaluation.completion_status == 'completed' else '仍未完成'
            history_records.append({
                'timestamp': evaluation.evaluated_at,
                'type': 'evaluation_created',
                'description': f'评价了需求: {evaluation.report.demand.title} ({status})',
                'user': evaluation.evaluator.username,
                'project': evaluation.report.demand.project.name
            })
    
    elif current_user.user_type == 'developer':
        # 开发者可以查看分配给自己的需求和自己提交的报告
        # 获取分配给自己的需求
        assigned_demands = Demand.query.filter_by(assigned_to=current_user.id).all()
        demand_ids = [demand.id for demand in assigned_demands]
        
        # 添加分配给自己的需求记录
        for demand in assigned_demands:
            history_records.append({
                'timestamp': demand.created_at,
                'type': 'demand_assigned',
                'description': f'分配了需求: {demand.title}',
                'user': demand.creator.username,
                'project': demand.project.name
            })
        
        # 获取自己提交的报告
        user_reports = Report.query.filter_by(reported_by=current_user.id).order_by(desc(Report.reported_at)).all()
        for report in user_reports:
            history_records.append({
                'timestamp': report.reported_at,
                'type': 'report_created',
                'description': f'报告了需求进度: {report.demand.title} ({report.progress}%)',
                'user': current_user.username,
                'project': report.demand.project.name
            })
    
    # 按时间排序
    history_records.sort(key=lambda x: x['timestamp'], reverse=True)
    
    # 限制显示最近的100条记录
    history_records = history_records[:100]
    
    return render_template('main/history.html', history_records=history_records)
