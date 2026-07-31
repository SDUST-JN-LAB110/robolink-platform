# Python API 示例

安装依赖：

```bash
python3 -m pip install requests
```

启动后端后进入本目录运行：

```bash
python auth_demo.py
python user_devices_demo.py
python playback_demo.py
python dashboard_demo.py
python alert_demo.py
python location_demo.py
python user_monitor_demo.py
python admin_devices_demo.py
python admin_monitor_channels_demo.py
python excel_export_demo.py
```

默认地址在 `common.py` 的 `BASE_URL`。默认账号为 `user/user123` 和 `admin/admin123`。`alert_demo.py`、`location_demo.py`、管理员示例会修改数据库；删除和覆盖类操作默认保留为注释，需要确认后手动取消注释。

