# PyDojo — Python 练习道场

基于 FastAPI + Vue 3 的交互式 Python 刷题网站，从 20 份 .docx 练习题文档自动解析生成，涵盖 10 章 376 道题目。

## 功能

- **章节练习** — 按章节刷题，逐题作答，实时进度追踪
- **随机练习** — 跨章节随机抽题，自定义数量和题型
- **自动判分** — 选择/判断/填空即时批改，简答/编程题提供参考答案自评
- **成绩解析** — 逐题显示正确答案和知识点解析

## 技术栈

| 层 | 技术 |
|----|------|
| 数据管道 | Python + pandoc |
| 后端 | FastAPI + Pydantic |
| 前端 | Vue 3 + TypeScript + Vite 5 + Pinia |
| 数据 | 静态 JSON（无数据库） |

## 项目结构

```
python-practice/
├── data/                   # 数据文件
│   ├── raw/                # 20 个原始 .docx
│   ├── markdown/           # pandoc 中间产物
│   └── chapters/           # 10 个 JSON + index.json
├── data-pipeline/          # 解析脚本
│   ├── merge_all.py        # 编排入口
│   ├── parse_chapter.py    # 核心解析器
│   ├── matcher.py          # 练习-答案匹配
│   ├── utils.py            # 工具函数
│   └── validate.py         # 校验器
├── backend/                # FastAPI 后端
│   ├── main.py
│   ├── routers/            # API 路由
│   ├── services/           # 数据加载 + 判题
│   └── models/             # Pydantic 模型
└── frontend/               # Vue 前端
    └── src/
        ├── views/          # 5 个页面
        ├── stores/         # Pinia 状态管理
        ├── api/            # Axios API 封装
        └── router/         # Vue Router 配置
```

## 快速启动

### 一键启动（推荐）

```bash
npm install        # 首次：安装 concurrently + 前后端依赖
npm run dev        # 同时启动后端 :8000 和前端 :5173
```

或双击 `start.bat`

### 首次部署：生成数据

```bash
cd data-pipeline
python merge_all.py   # 从 .docx 生成 JSON（需先安装 pandoc）
```

### 分别启动

```bash
# 终端 1 - 后端
cd backend && pip install -r requirements.txt && uvicorn main:app --reload --port 8000

# 终端 2 - 前端
cd frontend && npm install && npm run dev
```

浏览器访问 **http://localhost:5173**

## 题型覆盖

| 题型 | 判分方式 |
|------|----------|
| 选择题（单选/多选） | 自动对比 |
| 判断题 | 自动对比（支持 √/×/对/错 等输入） |
| 填空题 | 自动对比（标准化后比较） |
| 简答题 | 参考答案，用户自评 |
| 编程题 | 参考答案，用户自评 |
