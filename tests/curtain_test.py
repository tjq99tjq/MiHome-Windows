# SPDX-License-Identifier: GPL-3.0-or-later
"""离线测试，所有写入均由模拟接口接收。"""
import os
import threading
from unittest.mock import Mock
os.environ["QT_QPA_PLATFORM"] = "offscreen"
from PySide6.QtWidgets import QApplication
from app.core.models import DeviceInfo
from app.core.service import MijiaService
from app.ui.device_card import DeviceCard
from app.ui.main_window import MainWindow

app = QApplication.instance() or QApplication([])
dev = DeviceInfo("demo", "窗帘", "xiaomi.curtain.acn012", "", "书房", True)
svc = object.__new__(MijiaService)
svc._lock = threading.RLock()
svc._device_index = {"demo": (dev.model, "", "")}
svc._api = Mock()
svc._api.set_devices_prop.return_value = [{"code": 0}]
svc._specs_for = lambda ids: {"demo": {"properties": [
    {"name": name, "rw": rw, "method": {"siid": si, "piid": pi}}
    for name, rw, si, pi in [("on", "rw", 5, 1), ("motor-control", "w", 2, 1),
                             ("current-position", "r", 2, 3)]]}}
card = DeviceCard(dev)
card.show()
for position, label in [(0, "全关"), (60, "60%"), (100, "全开")]:
    svc._api.get_devices_prop.return_value = [
        dict(did="demo", siid=2, piid=3, code=0, value=position)]
    state = svc.power_state("demo")
    assert state is (position > 0)
    card.set_power_state(state)
    assert not card._power_btn.text()
    assert card._sub_label.text() == "书房 | " + label
    assert card._power_btn.toolTip().endswith("点击合上" if state else "点击拉开")
    assert card._power_btn.width() == card._power_btn.height()
    assert not card.grab().isNull()
    svc.set_power_state("demo", not state)
    svc._api.set_devices_prop.assert_called_with([
        dict(did="demo", siid=2, piid=1, value=int(state))])

window = Mock()
window._known_power = {}
window._consumables_in_scope.return_value = []
window._climate = {"a": {"temperature": 30}, "b": {"temperature": 14, "relative-humidity": 71},
                   "c": {"temperature": 21.5, "relative-humidity": 46}}
devices = [DeviceInfo(k, k, model, "", "书房", True) for k, model in
           zip("abc", ["xiaomi.switch.w1", "miaomiaoce.sensor_ht.t2", "miaomiaoce.sensor_ht.t9"])]
MainWindow._update_status_pills(window, devices)
window._temp_pill.setText.assert_called_with("21.5°C")
window._humidity_pill.setText.assert_called_with("46%")
MainWindow._update_status_pills(window, devices[:1])
window._temp_pill.setVisible.assert_called_with(False)
print("OK")
