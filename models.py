# 数据库模型定义
from datetime import datetime
from app import db, login_manager
from flask_login import UserMixin

# 用户模型
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    password = db.Column(db.String(50), nullable=False)
    user_type = db.Column(db.Enum('admin', 'requester', 'developer'), nullable=False)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    
    # 关系
    created_projects = db.relationship('Project', foreign_keys='Project.created_by', backref='creator', lazy=True)
    created_demands = db.relationship('Demand', foreign_keys='Demand.created_by', backref='creator', lazy=True)
    assigned_demands = db.relationship('Demand', foreign_keys='Demand.assigned_to', backref='assignee', lazy=True)
    reports = db.relationship('Report', foreign_keys='Report.reported_by', backref='creator', lazy=True)
    evaluations = db.relationship('Evaluation', backref='evaluator', lazy=True)

# 项目模型
class Project(db.Model):
    __tablename__ = 'projects'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    responsible_person = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    
    # 关系
    demands = db.relationship('Demand', backref='project', lazy=True)
    responsible = db.relationship('User', foreign_keys=[responsible_person], backref='responsible_projects')

# 需求模型
class Demand(db.Model):
    __tablename__ = 'demands'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255))
    file_path = db.Column(db.String(255))
    demand_type = db.Column(db.Enum('new_feature', 'change', 'bug'), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'))
    # 需求状态：'active'(活跃) 或 'abolished'(废除)
    status = db.Column(db.String(20), default='active', nullable=False)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    
    # 关系
    reports = db.relationship('Report', backref='demand', lazy=True)

# 进度报告模型
class Report(db.Model):
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    demand_id = db.Column(db.Integer, db.ForeignKey('demands.id'), nullable=False)
    progress = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255))
    status = db.Column(db.Enum('not_completed', 'completed'), nullable=False)
    reported_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    reported_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    
    # 关系
    evaluation = db.relationship('Evaluation', backref='report', uselist=False)

# 评价模型
class Evaluation(db.Model):
    __tablename__ = 'evaluations'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    report_id = db.Column(db.Integer, db.ForeignKey('reports.id'), nullable=False, unique=True)
    completion_status = db.Column(db.Enum('completed', 'not_completed'), nullable=False)
    evaluated_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    evaluated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)

# Flask-Login加载用户回调函数
@login_manager.user_loader
def load_user(user_id):
    # 确保user_id不是空字符串且可以转换为整数
    if user_id and user_id.strip():
        try:
            return User.query.get(int(user_id))
        except (ValueError, TypeError):
            return None
    return None
