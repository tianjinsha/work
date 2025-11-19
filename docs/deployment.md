# 部署说明

## 前端
- 安装 Node.js 18+
- 进入 `frontend` 目录执行 `npm install`
- 开发模式 `npm run dev`
- 构建 `npm run build`

## 后端
- 安装 Python 3.11+
- 进入 `backend` 目录执行 `pip install -r requirements.txt`
- 启动 `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

## 前后端联调
- 前端默认请求 `http://localhost:8000`
- 确保后端已启动

## 环境目录
- 后端存储目录 `backend/storage/{trace_id}`

## 代码质量
- 前端 `npm run lint`
- 前端测试 `npm test`
- 后端测试 `pytest`
