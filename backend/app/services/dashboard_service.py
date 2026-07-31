def summary() -> dict:
    return {"alert_count": 18, "video_channel_count": 12, "online_device_count": 3}


def device_status(device_id: int) -> dict:
    seed = device_id * 17
    return {
        "device_id": device_id,
        "running_status": "巡检中" if device_id % 2 else "待命",
        "battery": 55 + seed % 40,
        "speed": round(0.8 + (seed % 10) / 10, 1),
        "temperature": 32 + seed % 16,
        "network_quality": ["优秀", "良好", "一般"][device_id % 3],
        "online": True,
    }

