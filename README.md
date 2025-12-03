# 需求管理平台

这是一个基于Flask开发的需求管理平台，用于管理软件开发项目的需求、进度报告和评价。

## 系统功能

- **用户管理**：支持管理员、需求提交者、开发者三种角色
- **项目管理**：创建、编辑、删除项目
- **需求管理**：提交需求、分配开发者、查看需求进度
- **进度报告**：开发者提交进度报告，支持上传图片
- **评价功能**：需求提交者对完成的工作进行评价
- **历史记录**：查看系统操作历史
- **用户管理**：管理员可以添加、编辑、删除用户

## 技术栈

- **后端框架**：Flask 2.x
- **数据库**：SQLite（可配置为MySQL）
- **ORM**：SQLAlchemy
- **前端**：Bootstrap 4, jQuery
- **认证**：Flask-Login

## 安装说明

### 1. 克隆代码

```bash
git clone <repository-url>
cd demandplatform
```

### 2. 创建虚拟环境

```bash
python -m venv venv
```

### 3. 激活虚拟环境

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 4. 安装依赖

```bash
pip install -r requirements.txt
```

### 5. 配置数据库

编辑 `config.py` 文件，配置数据库连接信息：

```python
# 使用SQLite
SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'demand_platform.db')

# 或使用MySQL（需要安装mysql-connector-python）
# SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://username:password@localhost/database_name'
```

### 6. 运行应用

```bash
python app.py
```

系统将在 http://127.0.0.1:5000 启动

## 初始用户

首次运行时，系统会自动创建数据库表。请使用 `/auth/register` 路由创建管理员账户。

## 使用说明

1. **登录**：访问 `/auth/login` 登录系统
2. **创建项目**：管理员或需求提交者可以创建项目
3. **提交需求**：需求提交者可以在项目下提交需求
4. **分配需求**：管理员可以将需求分配给开发者
5. **提交报告**：开发者可以提交进度报告
6. **评价工作**：需求提交者可以评价已完成的工作
7. **查看历史**：所有用户可以查看操作历史

## 目录结构

```
demandplatform/
├── app.py                 # 应用主入口
├── config.py              # 应用配置
├── models.py              # 数据模型定义
├── requirements.txt       # 项目依赖
├── README.md              # 项目说明文档
├── auth/                  # 认证模块
│   ├── __init__.py
│   └── routes.py
├── main/                  # 主模块
│   ├── __init__.py
│   └── routes.py
├── project/               # 项目模块
│   ├── __init__.py
│   └── routes.py
├── demand/                # 需求模块
│   ├── __init__.py
│   └── routes.py
├── report/                # 报告模块
│   ├── __init__.py
│   └── routes.py
├── user/                  # 用户管理模块
│   ├── __init__.py
│   └── routes.py
├── static/                # 静态资源
│   └── uploads/           # 文件上传目录
└── templates/             # HTML模板
    ├── base.html          # 基础模板
    ├── auth/              # 认证相关模板
    ├── main/              # 主模块模板
    ├── project/           # 项目模块模板
    ├── demand/            # 需求模块模板
    ├── report/            # 报告模块模板
    └── user/              # 用户管理模板
```

## 注意事项

- 本系统为开发环境配置，生产环境需要额外的安全配置
- 文件上传功能支持PNG、JPG、JPEG、GIF格式，最大文件大小16MB
- 建议定期备份数据库
- 如需使用MySQL数据库，请安装mysql-connector-python并修改配置文件

## 许可证

MIT License
