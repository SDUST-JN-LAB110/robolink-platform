def resolve_stream_url(url_template: str, device_ip: str) -> str:
    return url_template.replace("{device_ip}", device_ip)

