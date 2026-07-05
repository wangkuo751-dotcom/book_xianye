# 闲页 SPACE 前端

闲下来翻阅书页，享受生活。

技术栈：Vue 3 + uni-app + Vite。

## 目录说明

- `src/common/api.js`：后端接口封装，默认请求 `http://127.0.0.1:8000`
- `src/common/session.js`：会员和管理员本地登录状态
- `src/pages/member/`：前台会员端页面
- `src/pages/admin/`：后台管理端页面

## 页面入口

前台会员端：

- `/pages/member/books`
- `/pages/member/login`
- `/pages/member/register`
- `/pages/member/cart`
- `/pages/member/orders`

后台管理端：

- `/pages/admin/login`
- `/pages/admin/categories`
- `/pages/admin/books`
- `/pages/admin/orders`

## 运行

先启动后端：

```powershell
cd D:\book_project\bookproject
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

再启动前端：

```powershell
cd D:\book_project\bookstore_frontend
pnpm install
pnpm dev:h5
```

默认管理员：

- 账号：`admin`
- 密码：`admin123`
