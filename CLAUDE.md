# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目定位

PyDojo — Python 练习道场：从结构化 .docx 练习题文档自动构建的交互式刷题网站。

## 技术栈

- 数据管道：Python + pandoc
- 后端：FastAPI + Pydantic（无数据库，JSON 文件作为数据源）
- 前端：Vue 3 + TypeScript + Vite 5 + Pinia + Vue Router + Axios

## 运行命令

### 数据管道

```bash
cd data-pipeline
python merge_all.py     # 重新生成所有 JSON（需先运行 pandoc 转换）
python validate.py ../data/chapters  # 单独校验
```

### 后端

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev        # 开发服务器，端口 5173
npm run build      # 生产构建
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/chapters` | 章节列表（id/标题/各题型数量） |
| GET | `/api/chapters/{id}` | 章节详情含题目（不含答案） |
| GET | `/api/chapters/{id}/answers` | 章节答案+解析（复习模式） |
| POST | `/api/chapters/{id}/submit` | 提交答案批量批改 |
| GET | `/api/practice/random?count=10&types=choice,tf` | 跨章节随机抽题 |
| POST | `/api/practice/submit` | 随机练习提交批改 |

## 项目结构

```
pydojo/
├── README.md
├── CLAUDE.md
├── data/                       # 数据文件（Git 跟踪）
│   ├── raw/                    # 原始 .docx（源数据）
│   ├── markdown/               # pandoc 中间产物（gitignore）
│   └── chapters/               # 结构化 JSON + index.json
├── data-pipeline/
│   ├── merge_all.py            # 编排：匹配→解析→输出→校验
│   ├── parse_chapter.py        # 核心：MD 解析 + 答案合并
│   ├── matcher.py              # 章节匹配（按标题，非编号）
│   ├── utils.py                # 文本标准化、答案提取正则
│   └── validate.py             # JSON 数据完整性校验
├── backend/
│   ├── requirements.txt
│   ├── config.py               # CORS、数据路径
│   ├── main.py                 # FastAPI 入口 + 路由注册
│   ├── models/schemas.py       # Pydantic 请求/响应模型
│   ├── services/
│   │   ├── data_loader.py      # 启动时加载 JSON 到内存
│   │   └── grading_service.py  # 五种题型判题逻辑
│   └── routers/
│       ├── chapters.py         # 章节列表/详情/答案
│       └── practice.py         # 随机练习 + 批改
└── frontend/
    ├── package.json
    ├── tsconfig.json
    ├── vite.config.ts          # Vue 插件 + /api 代理到 :8000
    └── src/
        ├── main.ts             # 入口（Pinia + Router + 全局样式）
        ├── App.vue             # 布局（侧边栏 + 主内容）
        ├── types/index.ts      # TypeScript 接口定义
        ├── api/index.ts        # Axios API 封装
        ├── router/index.ts     # 5 条路由（懒加载）
        ├── stores/practice.ts  # Pinia store（答题状态管理）
        ├── views/
        │   ├── HomeView.vue    # 章节卡片网格
        │   ├── ChapterView.vue # 章节详情 + 分节入口
        │   ├── QuizView.vue    # 答题页（核心）
        │   ├── ResultView.vue  # 成绩 + 逐题解析
        │   └── PracticeView.vue# 随机练习设置 + 答题
        └── styles/theme.css    # 全局设计系统
```

## 数据格式

每章 JSON 结构：

```
Chapter
├── id, title, order, total_questions
└── sections[]
    └── Section
        ├── order, name, type
        └── questions[]
            └── Question
                ├── id         # "ch01-si-05" (章-题型缩写-题号)
                ├── type       # single_choice | true_false | fill_blank | short_answer | coding
                ├── stem       # 题干
                ├── choices[]  # 仅选择题
                ├── is_multi_select  # 仅选择题
                ├── answer     # 答案（前端请求时不返回）
                └── explanation # 解析（可选）
```

## 判题规则

| 题型 | 判分逻辑 |
|------|----------|
| 选择题 | 标准化大写后集合比较（多选全对才得分） |
| 判断题 | 接受 √/×/对/错/true/false 等输入 |
| 填空题 | trim + 标点标准化后逐空比较 |
| 简答题 | 不自动判分，返回参考答案由用户自评 |
| 编程题 | 不自动判分，返回参考答案由用户自评 |

## 注意事项

1. **数据源更新**：修改 data/raw/ 中的 .docx 后，重新运行 `python data-pipeline/merge_all.py` 并重启后端
2. **前端代理**：Vite 配置了 `/api` 代理到 `localhost:8000`，后端加 CORS 兜底
3. **无数据库**：所有数据在启动时加载到内存，JSON 文件即数据源
4. **章节匹配**：data-pipeline/matcher.py 按标题文本匹配练习和答案，因为原文件编号有错位（02-05）
5. **选项解析**：支持同行选项（`A. xx B. xx`）和跨行选项两种格式
