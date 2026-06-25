# PPT LLM Platform Demo Guide

## 项目概述
这是一个AI驱动的PPT大纲生成平台，用户可以通过输入主题或上传文档，让AI自动生成专业的PPT大纲。

## 功能特性
- 用户注册和登录系统
- AI智能大纲生成
- 多格式文件支持（TXT、PDF、DOCX）
- 多种大纲风格选择
- 项目管理和保存
- 大纲编辑和自定义
- 响应式设计

## 技术栈
### 前端
- Vue 3 + TypeScript
- Element Plus UI组件库
- Pinia状态管理
- Axios HTTP客户端

### 后端
- Flask Web框架
- SQLAlchemy ORM
- JWT身份验证
- 集成现有的AI大纲生成功能

## 快速开始

### 1. 启动后端服务
```bash
cd backend
pip install -r requirements.txt
python app.py
```

### 2. 启动前端服务
```bash
cd frontend/ppt-llm-platform
npm install
npm run dev
```

### 3. 访问应用
打开浏览器访问: http://localhost:5173

## 使用演示

### 用户注册/登录
1. 点击右上角的"注册"按钮
2. 填写用户名、邮箱和密码
3. 点击"注册"完成账户创建
4. 使用用户名和密码登录

### 创建新项目
1. 点击"新建项目"按钮
2. 输入项目名称
3. 选择输入方式（文本或文件）
4. 如果选择文本：输入主题内容
5. 如果选择文件：上传TXT、PDF或DOCX文件
6. 选择大纲风格（学术、商务、技术、创意）
7. 设置页数范围
8. 点击"生成大纲"

### 查看和编辑大纲
1. 在项目列表中点击"打开项目"
2. 查看生成的PPT大纲结构
3. 点击幻灯片可以编辑标题和内容要点
4. 可以添加或删除要点
5. 编辑完成后点击"保存"

### 项目管理
- 查看所有项目列表
- 复制现有项目
- 删除不需要的项目
- 导出项目为大纲

## API接口说明

### 认证接口
- `POST /api/register` - 用户注册
- `POST /api/login` - 用户登录

### 项目接口
- `GET /api/projects` - 获取项目列表
- `POST /api/projects` - 创建新项目
- `GET /api/projects/{id}` - 获取项目详情
- `PUT /api/projects/{id}` - 更新项目
- `DELETE /api/projects/{id}` - 删除项目

### AI接口
- `POST /api/generate-outline` - 生成PPT大纲
- `POST /api/upload-file` - 上传文件处理

## 数据库结构

### 用户表 (users)
- id: 主键
- username: 用户名
- email: 邮箱
- password_hash: 密码哈希
- created_at: 创建时间

### 项目表 (projects)
- id: 主键
- title: 项目标题
- description: 项目描述
- content: 原始内容
- outline_data: 大纲数据（JSON）
- status: 状态（draft/completed）
- user_id: 用户ID（外键）
- created_at: 创建时间
- updated_at: 更新时间