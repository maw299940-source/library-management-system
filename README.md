# 🏛️ 图书馆管理系统

基于 Flask + MySQL 开发的现代化图书馆管理系统，支持图书管理、用户管理、借阅管理等核心功能，采用模块化设计和 RESTful API 架构。

## ✨ 核心功能

### 👥 用户管理
- ✅ 多角色用户系统（学生、教师、管理员）
- ✅ 安全的注册与登录（bcrypt密码加密）
- ✅ 个人资料管理与权限控制
- ✅ 用户状态管理（激活/禁用）

### 📚 图书管理
- ✅ 图书信息的增删改查（CRUD）
- ✅ 支持多条件组合搜索与分页展示
- ✅ ISBN唯一性校验与图书库存管理
- ✅ 图书分类与馆藏位置管理

### 🔄 借阅管理
- ✅ 图书借阅与归还流程
- ✅ 自动库存更新与借阅状态追踪
- ✅ 借阅记录查询与历史追踪
- ✅ 逾期管理与提醒功能

### 📊 数据统计
- ✅ 图书库存统计分析
- ✅ 借阅记录统计报表
- ✅ 用户活跃度统计
- ✅ 系统运行状态监控

## 🛠️ 技术架构

### 后端技术栈
| 技术 | 用途 | 版本 |
|------|------|------|
| Python | 编程语言 | 3.9+ |
| Flask | Web框架 | 2.3.3 |
| Flask-SQLAlchemy | ORM框架 | 3.0.5 |
| Flask-Login | 用户认证 | 0.6.2 |
| Flask-Bcrypt | 密码加密 | 1.0.1 |
| Flask-CORS | 跨域支持 | 4.0.0 |
| PyMySQL | MySQL驱动 | 1.1.0 |
| SQLAlchemy | 数据库ORM | 2.0.19 |

### 前端技术栈
- HTML5 + CSS3 + JavaScript（原生）
- 响应式设计，适配多种设备
- AJAX异步数据加载
- Bootstrap样式优化

### 数据库
- MySQL 8.0+（主数据库）
- 支持UTF-8编码（中文数据）
- 外键约束与事务支持

## 🚀 快速开始

### 环境要求
- Python 3.9 或更高版本
- MySQL 8.0 或更高版本
- pip（Python包管理器）
- Git（版本控制）

### 安装步骤

#### 1. 克隆项目
```bash
# 克隆仓库到本地
git clone https://github.com/maw299940/library-management-system.git

# 进入项目目录
cd library-management-system

2.安装依赖
# 使用pip安装所需包
pip install -r requirements.txt

3.数据库配置
-- 登录MySQL（使用您的MySQL密码）
mysql -u root -p

-- 创建数据库
CREATE DATABASE library_system 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- 验证数据库创建
SHOW DATABASES;

-- 退出MySQL
exit;

4.运行应用
# 启动Flask应用
python app.py

5.访问系统
主页面：http://localhost:5000

图书列表：http://localhost:5000/books

用户注册：http://localhost:5000/auth/register

用户登录：http://localhost:5000/auth/login

项目结构
library-management-system/
├── app.py                 # Flask应用主文件
├── extensions.py          # Flask扩展实例（db, bcrypt等）
├── requirements.txt       # Python依赖包列表
├── README.md             # 项目说明文档
├── .gitignore            # Git忽略文件配置
│
├── models/               # 数据模型层
│   ├── user.py           # 用户模型（User）
│   ├── book.py           # 图书模型（Book）
│   └── borrow_record.py  # 借阅记录模型（BorrowRecord）
│
├── routes/               # 路由控制器层
│   ├── auth.py           # 用户认证路由
│   ├── books.py          # 图书管理路由
│   └── borrow.py         # 借阅管理路由
│
└── templates/            # 前端视图层
    ├── index.html        # 系统首页
    ├── login.html        # 用户登录页面
    └── register.html     # 用户注册页面
