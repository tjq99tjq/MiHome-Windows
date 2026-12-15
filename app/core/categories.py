# SPDX-License-Identifier: GPL-3.0-or-later
"""主页设备分类，仅影响本地展示。"""
from app.core.models import DeviceInfo

ORDER = ("灯光", "风扇", "风扇灯", "空调", "窗帘", "温湿度计", "开关与插座",
         "音箱", "安防", "净水", "其他设备")

KINDS = {
    "light": "灯光", "lamp": "灯光", "night-light": "灯光",
    "fan": "风扇", "ceiling-fan": "风扇", "air-conditioner": "空调",
    "curtain": "窗帘", "window-opener": "窗帘", "roller-shutter": "窗帘",
    "switch": "开关与插座", "outlet": "开关与插座", "plug": "开关与插座",
    "speaker": "音箱", "lock": "安防", "safe-box": "安防",
    "camera": "安防", "water-purifier": "净水",
}


def category(device: DeviceInfo) -> str:
    if device.climate_sensor:
        return "温湿度计"
    urn = (device.spec_type or "").split(":")
    model = (device.model or "").split(".")
    kind = urn[3] if len(urn) > 3 else (model[1] if len(model) > 1 else "")
    name = device.name.strip()
    if device.model == "xiaomi.light.cfan01" or "风扇灯" in name or "吊扇灯" in name:
        return "风扇灯"
    # 多数墙壁开关按所接灯具命名，按用途归类。
    if kind in ("switch", "outlet", "plug", ""):
        for words, group in [(("窗帘", "纱帘"), "窗帘"), (("空调",), "空调"),
                             (("风扇", "吊扇", "排气扇"), "风扇"), (("灯",), "灯光")]:
            if any(word in name for word in words):
                return group
    return KINDS.get(kind, "其他设备")


def groups(devices, grouped):
    if not grouped:
        return [("", devices)]
    buckets = {title: [] for title in ORDER}
    for device in devices:
        buckets[category(device)].append(device)
    return [(title, items) for title, items in buckets.items() if items]
