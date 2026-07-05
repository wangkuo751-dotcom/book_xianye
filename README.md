# 闲页 SPACE

闲页 SPACE 是一个图书商城与阅读平台练习项目，包含 FastAPI 后端和 uni-app/Vue 前端。

## 目录

- `bookproject/`：FastAPI 后端、数据库模型、接口、测试与 Alembic 迁移。
- `bookstore_frontend/`：uni-app H5 前端。
- `docs/`：项目笔记与阶段记录。

## 本地启动

后端：

```powershell
cd bookproject
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

前端：

```powershell
cd bookstore_frontend
pnpm dev:h5
```

浏览器访问：

```text
http://127.0.0.1:5173
```

## 环境变量

本地密钥写在 `bookproject/.env`，该文件已被 `.gitignore` 忽略，不会上传。常用配置名：

- `MAIL_USERNAME`
- `MAIL_PASSWORD` 或 `MAIL_AUTH_CODE`
- `DEEPSEEK_API_KEY`
- `ALIPAY_APP_ID`
- `ALIPAY_APP_PRIVATE_KEY`
- `ALIPAY_APP_PUBLIC_KEY`

## 验证

```powershell
cd bookproject
.\.venv\Scripts\python.exe -m pytest

cd ..\bookstore_frontend
pnpm build:h5
```
