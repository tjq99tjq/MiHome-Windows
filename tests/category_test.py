# SPDX-License-Identifier: GPL-3.0-or-later
"""离线验证分区、平铺和切换房间的温湿度。"""
import os
from unittest.mock import Mock
from tests._isolate import isolate

isolate()
os.environ["QT_QPA_PLATFORM"] = "offscreen"
from PySide6.QtWidgets import QApplication
from app.core import settings_store
from app.core.models import DeviceInfo
from app.core.categories import groups
from app.ui.main_window import MainWindow, _SCENE_TAB

app = QApplication([])
devices = [DeviceInfo(str(i), name, model, "家", room, True)
           for i, (room, name, model) in enumerate([
               ("厨房", "吸顶灯", "mi.switch.w1"), ("厨房", "灯", "xiaomi.light.cfan01"),
               ("厨房", "风扇", "mi.fan.v1"), ("厨房", "温湿度计", "mi.sensor_ht.t9"),
               ("卧室", "温湿度计", "mi.sensor_ht.t9"), ("卧室", "窗帘", "mi.curtain.v1")])]
assert [k for k, _ in groups(devices, True)] == ["灯光", "风扇", "风扇灯", "窗帘", "温湿度计"]
assert groups(devices, False)[0][1] == devices
win = MainWindow()
for name in ("_refresh_power_states", "_load_card_icons", "_maybe_localize_names", "_load_scenes"):
    setattr(win, name, Mock())
win.show()
win.resize(1400, 800)
app.processEvents()
calls = []
def metrics(dids, selections, climate, candidates):
    calls.append(list(dids))
    climate.update({"3": {"temperature": 20, "relative-humidity": 51},
                    "4": {"temperature": 22, "relative-humidity": 60}})
    return {"3": "20.0°C 51%", "4": "22.0°C 60%"}
win._service.read_metrics = metrics
win._jobs.submit = lambda job, on_success, **kw: on_success(job())
win._apply_devices(devices)
for room, sensor, temp, hum, count in [("厨房", "3", "20.0°C", "51%", 4), ("卧室", "4", "22.0°C", "60%", 2)]:
    before = len(calls)
    win._select_room(room)
    assert len(calls) > before and sensor in calls[-1]
    for mode in (1, 0):
        win._views.button(mode).click()
        app.processEvents()
        assert settings_store.get_group_devices() == bool(mode)
        assert len(win._cards) == count
        assert win._temp_pill.text() == temp and win._humidity_pill.text() == hum
        assert win._light_pill.isVisible() and win._light_pill.text() == "开启 0"
        assert temp in win._cards[sensor]._sub_label.text()
        positions = [win._grid.getItemPosition(i)[:2] for i in range(win._grid.count())]
        assert len(positions) == len(set(positions))
        assert win._grid.count() == count * (1 + mode)
        win._grid.activate()
        cards = sorted(win._cards.values(), key=lambda c: (c.y(), c.x()))
        assert cards[0].x() == 0
        for left, right in zip(cards, cards[1:]):
            if left.y() == right.y():
                assert right.x() - left.x() == left.width() + win._grid.horizontalSpacing()
            else:
                assert right.x() == 0
win._select_room(_SCENE_TAB)
assert win._view_switch.isHidden()
win.request_force_quit()
print("OK")
