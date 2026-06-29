# 织文 · AI 全文生成

一个前后端分离的 AI 全文生成示例：前端使用 Vue 3 + Ant Design Vue，后端使用 FastAPI，接口遵循 RESTful 风格。

## 功能

- 通过主题、目的、受众、风格、字数、关键词和提纲生成完整文章
- 生成结果包含标题、摘要、文章脉络与 Markdown 正文
- 查看与删除本次服务运行期间的生成历史
- 默认演示模式无需 API Key；也支持 OpenAI 兼容的 `chat/completions` 接口
- FastAPI 自动生成 Swagger、ReDoc 和 OpenAPI JSON

## 项目结构

```text
langchain_demo/
├─ frontend/                 # Vue 3 + Ant Design Vue，端口 9000
│  └─ src/
│     ├─ App.vue             # 生成指导、表单、结果与历史
│     ├─ api.ts              # REST API 客户端
│     └─ styles.css          # 响应式界面样式
└─ backend/                  # FastAPI，端口 9001
   ├─ app/
   │  ├─ routers/            # RESTful 路由
   │  ├─ services/           # AI 生成服务
   │  ├─ repository.py       # 内存文章仓库
   │  └─ main.py             # FastAPI 入口
   ├─ scripts/export_openapi.py
   └─ tests/
```

## 启动后端（9001）

需要 Python 3.11 或更高版本。

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 9001
```

默认使用 `demo` 模式，不需要密钥。如果需要接入真实 AI，复制 `backend/.env.example` 中的配置并在启动前设置环境变量：

```powershell
$env:AI_MODE = "openai"
$env:AI_API_KEY = "你的密钥"
$env:AI_BASE_URL = "https://api.openai.com/v1"
$env:AI_MODEL = "gpt-4.1-mini"
```

`AI_BASE_URL` 可以替换成任何提供 OpenAI 兼容 `chat/completions` 接口的服务地址。

## 启动前端（9000）

需要 Node.js 20 或更高版本。

```powershell
cd frontend
npm install
npm run dev
```

访问：

- 前端：[http://localhost:9000](http://localhost:9000)
- Swagger：[http://localhost:9001/docs](http://localhost:9001/docs)
- ReDoc：[http://localhost:9001/redoc](http://localhost:9001/redoc)
- OpenAPI JSON：[http://localhost:9001/openapi.json](http://localhost:9001/openapi.json)

开发环境中，Vite 会将 `/api` 请求代理到 `http://127.0.0.1:9001`。

## REST API

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| `GET` | `/api/v1/health` | 健康检查 |
| `POST` | `/api/v1/articles` | 生成并创建文章 |
| `GET` | `/api/v1/articles` | 获取文章列表 |
| `GET` | `/api/v1/articles/{id}` | 获取文章详情 |
| `DELETE` | `/api/v1/articles/{id}` | 删除文章 |

导出一份可提交或导入其他工具的 OpenAPI 文件：

```powershell
cd backend
python scripts/export_openapi.py
```

生成结果为 `backend/openapi.json`。

## 验证

```powershell
# 后端
cd backend
pytest

# 前端
cd frontend
npm run build
```

当前文章历史保存在后端内存中，服务重启后会清空。生产环境可将 `ArticleRepository` 替换为数据库实现。
