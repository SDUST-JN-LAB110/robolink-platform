# 异构智能无人协同平台

异构智能无人协同平台用于统一管理机械狗、无人机、人形机器人和无人车，提供用户中控台与管理员配置端。当前版本完成登录权限、设备管理、视频流配置、全局监控通道、告警上报、MySQL 队列式任务分配、位置上报与 Canvas 坐标展示、Excel 导入导出等核心能力。

导航地图、路径规划、真实设备状态、高级调度算法和生产级视频预览缓存为明确保留的后续开发内容，代码中已保留接口、组件和扩展函数。

![Dashboard](preview1.png)
![ManageView](preview2.png)

## 功能列表

- 登录与 USER/ADMIN 权限控制，默认 `user/user123`、`admin/admin123`
- 用户端设备切换、当前设备视频流播放、全局监控播放
- 告警上报、告警查询、任务队列、任务分配状态查询
- 位置上报、`device_id=-1` 查询全部最新位置、Canvas Demo 绘制
- 管理员设备增删改查、设备视频流管理、监控通道管理
- Excel 模板下载、导入预览、重复覆盖/跳过/取消、Excel 导出脱敏
- `{device_ip}` 视频流地址占位符集中替换
- 播放配置接口 `Cache-Control: no-store`，流密码应用层加密保存

## 技术架构

前端使用 Vue 3、TypeScript、Vite、Ant Design Vue、Vue Router、Pinia、Axios。后端使用 FastAPI、Pydantic v2、SQLAlchemy 2.x、Alembic、MySQL 8、JWT、passlib/bcrypt、openpyxl。FFmpeg 用于监控通道第 10 帧预览抽取，失败时返回占位图。告警队列当前由 MySQL 表 `alert_task_queue` 和后台 Worker 实现。

## 项目目录

```text
frontend/       Vue 3 前端
backend/        FastAPI 后端、模型、迁移、测试
docs/           部署、数据库、API、后期开发文档
examples/api/   每个 API 的 Python requests 调用示例
```

## 快速开始

```bash
cd /Users/dobetoos/Documents/robolink-platform
mysql -uroot -p -e "CREATE DATABASE robolink_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
mysql -uroot -p -e "CREATE USER 'robolink'@'localhost' IDENTIFIED BY 'robolink_password'; GRANT ALL PRIVILEGES ON robolink_platform.* TO 'robolink'@'localhost'; FLUSH PRIVILEGES;"
cp backend/.env.example backend/.env
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python -m app.db.init_db
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

另开终端：

```bash
cd /Users/dobetoos/Documents/robolink-platform/frontend
cp .env.example .env
npm install
npm run dev
```

浏览器访问 `http://127.0.0.1:5173`。普通用户登录后进入 `/dashboard`，管理员登录后进入 `/admin/devices`。

## 常见问题

- MySQL 无法连接：检查 `backend/.env` 的 `DATABASE_URL`、数据库名、用户授权和 MySQL 服务状态。
- FFmpeg 未安装：执行 `ffmpeg -version` 验证；未安装时监控预览会返回占位图。
- WebRTC 无法自动播放：浏览器通常要求静音自动播放，`StreamPlayer` 默认静音。
- `{device_ip}` 没有被替换：确认 URL 模板包含精确字符串 `{device_ip}`，替换只在读取播放配置和列表响应时发生。
- 监控预览提取失败：检查流地址可达性、FFmpeg 支持和网络权限；失败不会影响列表。
- 页面出现 401：Token 失效或未登录，重新登录即可。
- 页面出现 403：普通用户访问了管理员路由或 `/api/admin/**`。
- CORS 错误：把前端地址加入后端 `CORS_ORIGINS`。
- 账号密码为空的监控通道：允许直接保存和播放，无鉴权时播放配置不会强制返回凭证。

