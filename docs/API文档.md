# API 文档

统一前缀为 `/api`。成功响应：`{"code":0,"message":"success","data":...}`。错误响应：`{"code":40001,"message":"错误信息","data":null}`，同时返回正确 HTTP 状态码。除登录外均需要 Header：`Authorization: Bearer <JWT>`。

## 认证

### 登录

- 方法：`POST /api/auth/login`
- 角色：公开
- 请求体：`username`、`password`
- 成功：返回 `access_token`、`token_type`、`role`、`username`
- 失败：401，用户名或密码错误
- 示例：`examples/api/auth_demo.py`

### 当前用户

- 方法：`GET /api/auth/me`
- 角色：USER/ADMIN
- 成功：返回 `id`、`username`、`role`
- 失败：401
- 示例：`examples/api/auth_demo.py`

## 用户端设备

### 设备列表

- 方法：`GET /api/devices`
- 角色：USER/ADMIN
- 成功：设备数组，包含 `stream_count`
- 适合轮询：低频
- 示例：`examples/api/user_devices_demo.py`

### 设备详情

- 方法：`GET /api/devices/{device_id}`
- Path：`device_id`
- 成功：设备字段和视频流配置，密码只返回状态

### 设备视频流

- 方法：`GET /api/devices/{device_id}/streams`
- 成功：`url_template`、`resolved_url`、`stream_type`、`protocol`、`has_username`、`has_password`
- 幂等：是

## 播放配置

- `POST /api/playback/device-streams/{stream_id}/config`
- `POST /api/playback/monitor-channels/{channel_id}/config`
- 角色：USER/ADMIN
- 响应 Header：`Cache-Control: no-store`
- 成功：`url`、`protocol`、`username`、`password`、`has_auth`
- 说明：凭证仅用于当前播放，前端不得持久化
- 示例：`examples/api/playback_demo.py`

## 中控台

- `GET /api/dashboard/summary`：返回预警次数、视频通道数量、设备上线数目。适合低频刷新。
- `GET /api/dashboard/device-status?device_id=1`：返回运行状态、电量、速度、温度、网络质量。适合 10 秒轮询。
- 示例：`examples/api/dashboard_demo.py`

## 告警

### 告警上报

- 方法：`POST /api/alert_event_push`
- 请求体：`event_name`、`severity(HIGH/MEDIUM/LOW)`、`occurred_at`、`reporting_device_id`、`location_text`、`raw_payload`
- 事务：同事务写 `alert_events` 和 `alert_task_queue`
- 成功：`alert_event_id`、`queue_task_id`
- 示例：`examples/api/alert_demo.py`

### 告警查询

- 方法：`GET /api/alert_event_get`
- Query：`limit` 默认 10，`all` 默认 false，`page`，`page_size`
- 分页：`all=true` 时使用 `page/page_size`
- 适合轮询：5 秒

### 任务状态

- 方法：`GET /api/alert_event_assign_state`
- Query：`event_id` 可选，`limit`，`all`，`page`，`page_size`
- 未分配字段返回 null，前端显示“未处置”
- 适合轮询：5 秒

## 位置

- `POST /api/location_push`：请求体 `device_id`、`x`、`y`、`reported_at`，校验设备存在并保存最新位置。
- `GET /api/location_get?device_id=1`：查询单设备；`device_id=-1` 查询全部已有位置设备。
- 示例：`examples/api/location_demo.py`

## 用户端监控

- `GET /api/monitor-channels`：返回全局监控通道数组，不返回真实密码。
- `GET /api/monitor-channels/{id}/preview?frame=10`：返回 JPEG，Content-Type `image/jpeg`，失败返回占位图并设置 `X-Preview-Status: unavailable`。
- 示例：`examples/api/user_monitor_demo.py`

## 管理员设备

- 角色：ADMIN；普通用户访问返回 403。
- `POST /api/admin/devices`：创建设备和视频流，同事务保存。
- `PUT /api/admin/devices/{id}`：修改设备，密码留空保持原密码，`clear_password=true` 清除。
- `DELETE /api/admin/devices/{id}`：删除单设备。
- `POST /api/admin/devices/batch-delete`：请求体 `ids`。
- `GET /api/admin/devices/import-template`：下载 `.xlsx`，Content-Type 为 Office Open XML。
- `POST /api/admin/devices/import/preview`：`multipart/form-data`，文件字段 `file`，只允许 `.xlsx`，大小限制由 `UPLOAD_MAX_BYTES` 控制。
- `POST /api/admin/devices/import/confirm`：请求 `preview_token`、`duplicate_strategy(overwrite|skip|cancel)`。
- `GET /api/admin/devices/export`：导出 `.xlsx`，密码脱敏。
- 示例：`examples/api/admin_devices_demo.py`、`excel_import_demo.py`、`excel_export_demo.py`

## 管理员监控通道

- `POST /api/admin/monitor-channels`：`monitor_name`、`webrtc_url` 必填，`webrtc_url` 允许重复；`username/password/tags` 非必填。
- `PUT /api/admin/monitor-channels/{id}`：密码留空保持，`clear_password=true` 清除。
- `DELETE /api/admin/monitor-channels/{id}`：单行删除。
- `POST /api/admin/monitor-channels/batch-delete`：请求体 `ids`、`current_password`，会重新校验管理员密码。
- `GET /api/admin/monitor-channels/import-template`
- `POST /api/admin/monitor-channels/import/preview`
- `POST /api/admin/monitor-channels/import/confirm`
- `GET /api/admin/monitor-channels/export`
- 示例：`examples/api/admin_monitor_channels_demo.py`

## Python 保存下载文件示例

```python
from pathlib import Path
import requests

res = requests.get("http://127.0.0.1:8000/api/admin/monitor-channels/export", headers=headers, timeout=10)
res.raise_for_status()
Path("monitor_channels.xlsx").write_bytes(res.content)
```
