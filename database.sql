-- 需求平台数据库结构设计
-- MySQL 8.4.0

-- 用户表
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(50) NOT NULL,  -- 根据需求，无需加密
    user_type ENUM('admin', 'requester', 'developer') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 项目表
CREATE TABLE projects (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_by INT NOT NULL,  -- 关联用户表（需求提交者）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(id)
);

-- 需求表
CREATE TABLE demands (
    id INT PRIMARY KEY AUTO_INCREMENT,
    project_id INT NOT NULL,  -- 关联项目表
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    image_path VARCHAR(255),  -- 可选图片路径
    demand_type ENUM('new_feature', 'change', 'bug') NOT NULL,
    created_by INT NOT NULL,  -- 关联用户表（需求提交者）
    assigned_to INT,  -- 关联用户表（开发者）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id),
    FOREIGN KEY (created_by) REFERENCES users(id),
    FOREIGN KEY (assigned_to) REFERENCES users(id)
);

-- 进度报告表
CREATE TABLE reports (
    id INT PRIMARY KEY AUTO_INCREMENT,
    demand_id INT NOT NULL,  -- 关联需求表
    progress INT NOT NULL,  -- 完成进度（0-100）
    description TEXT NOT NULL,
    image_path VARCHAR(255),  -- 可选图片路径
    status ENUM('not_completed', 'completed') NOT NULL,
    reported_by INT NOT NULL,  -- 关联用户表（开发者）
    reported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (demand_id) REFERENCES demands(id),
    FOREIGN KEY (reported_by) REFERENCES users(id)
);

-- 评价表
CREATE TABLE evaluations (
    id INT PRIMARY KEY AUTO_INCREMENT,
    report_id INT NOT NULL,  -- 关联进度报告表
    completion_status ENUM('completed', 'not_completed') NOT NULL,  -- 完成度确认
    evaluated_by INT NOT NULL,  -- 关联用户表（需求提交者）
    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (report_id) REFERENCES reports(id),
    FOREIGN KEY (evaluated_by) REFERENCES users(id),
    UNIQUE KEY unique_report_evaluation (report_id)  -- 确保每个报告只能被评价一次
);

-- 插入初始管理员账户
INSERT INTO users (username, password, user_type) VALUES ('admin', 'admin', 'admin');
