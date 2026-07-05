# 闲页 SPACE 免费试读 MVP Design

## Goal

把现有书城升级成“可免费试读、由大模型辅助推荐”的最小可用版本。用户在首页输入阅读兴趣后，可获得 AI 推荐；用户点进图书详情后，可查看平台提供的免费试读内容。

## Scope

第一阶段选择方案 A：保留现有购书、购物车、订单流程，只新增免费阅读/试读能力和 AI 推荐入口。不做完整阅读社区、不做收藏夹、不做阅读进度、不做用户长期偏好画像。

第二阶段转向方案 B：会员首页从传统“商品列表”调整为阅读平台首页。免费阅读和 AI 推荐成为第一屏主入口，分类搜索和购物/订单入口保留为次级能力。

## Backend Design

后端在现有 `Book` 数据模型上增加试读相关字段：

- `isFree`: 是否免费试读
- `previewTitle`: 试读标题
- `previewContent`: 试读正文

新增接口：

- `GET /books/{book_id}/preview`

返回图书基本信息、免费标识和试读内容。不存在的图书沿用现有 404 行为。

AI 推荐继续使用现有 DeepSeek 接口 `POST /ai/book-recommendations`，前端把用户输入发送给它并展示结果。

## Frontend Design

首页第一阶段保留分类和搜索列表，增加：

- 使用上传的闲页 logo 作为品牌入口
- AI 推荐输入框
- 推荐结果展示区
- 图书卡片免费试读标识

图书详情页增加：

- “免费试读”按钮
- 试读内容面板
- 保留“加入购物车”按钮，避免破坏原购买流程

第二阶段首页结构：

- 顶部使用 logo、品牌标语和平台定位
- 第一屏突出 AI 推荐输入框和“进入免费书库”
- 免费书库作为主要内容区域，图书卡片主按钮为“开始试读”
- 分类搜索保留为“探索书库”的辅助筛选
- 购物车、订单和登录作为右上角/次级入口

第三阶段选择方案 C：做完整 AI 书屋第一版。新增用户阅读画像能力，包括偏好、收藏、历史、进度和基于这些数据的个性化推荐。

第三阶段后端接口：

- `GET /reading/preferences?uid=...`：读取用户阅读偏好
- `PUT /reading/preferences`：保存偏好主题、阅读心情和阅读目标
- `GET /reading/favorites?uid=...`：读取收藏图书
- `POST /reading/favorites`：收藏图书
- `DELETE /reading/favorites/{book_id}?uid=...`：取消收藏
- `GET /reading/history?uid=...`：读取最近阅读历史
- `POST /reading/history`：记录阅读动作
- `GET /reading/progress?uid=...`：读取阅读进度
- `PUT /reading/progress`：保存某本书的阅读进度
- `POST /ai/personalized-recommendations`：结合偏好、收藏、历史、进度和平台书库生成个性化推荐

第三阶段前端体验：

- 首页增加“我的阅读空间”：偏好设置、个性化推荐、收藏、历史和进度摘要
- 详情页增加收藏按钮
- 用户点击免费试读后自动记录历史并更新进度
- 未登录用户仍可浏览和试读，但偏好、收藏、历史、进度需要登录

## Testing

后端新增接口测试覆盖：

- 图书详情包含免费试读标识
- `GET /books/{book_id}/preview` 返回试读内容

前端通过 `pnpm build:h5` 验证编译通过。
