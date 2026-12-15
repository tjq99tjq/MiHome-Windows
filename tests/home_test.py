# SPDX-License-Identifier: GPL-3.0-or-later
"""使用临时数据目录验证默认家庭和临时切换。"""
import os
from tempfile import TemporaryDirectory
from unittest.mock import Mock

os.environ["QT_QPA_PLATFORM"] = "offscreen"
from PySide6.QtWidgets import QApplication
from app.core import settings_store
from app.core.models import DeviceInfo
from app.ui.main_window import MainWindow, _ALL_HOMES
from app.ui.settings_dialog import SettingsDialog

app = QApplication.instance() or QApplication([])
with TemporaryDirectory() as tmp:
    os.environ["MIHOME_DATA_DIR"] = tmp
    devices = [DeviceInfo(name, "灯", "demo", name, "书房", True)
               for name in ("家庭甲", "家庭乙")]
    assert settings_store.get_default_home() == ""
    settings_store.set_default_home("家庭乙")
    settings_store.set_default_tab("书房")
    dialog = SettingsDialog(devices=devices)
    assert dialog._home_combo.currentText() == "家庭乙"
    assert dialog._home_combo.itemText(0) == "全部家庭"
    window = Mock()
    window._show_scene_tab = False
    window._room_initialized = False
    window._current_home = ""
    window._natural_tabs = lambda: MainWindow._natural_tabs(window)
    window._preferred_room = lambda: MainWindow._preferred_room(window)
    MainWindow._apply_devices(window, devices)
    assert (window._current_home, window._current_room) == ("家庭乙", "书房")
    MainWindow._select_home(window, "家庭甲")
    MainWindow._apply_devices(window, devices)
    assert window._current_home == "家庭甲"
    assert settings_store.get_default_home() == "家庭乙"
    window._room_initialized = False
    MainWindow._apply_devices(window, devices[:1])
    assert window._current_home == _ALL_HOMES
    settings_store.set_default_home("")
    window._room_initialized = False
    MainWindow._apply_devices(window, devices)
    assert window._current_home == _ALL_HOMES
# 设备无房间、家庭编号与房间记录冲突、共享设备、完全无法归属的设备。
from app.core.service import MijiaService
import threading
service = object.__new__(MijiaService)
service._lock = threading.RLock()
service._api = Mock()
service._api.get_homes_list.return_value = [
    {"id": 1, "name": "甲", "roomlist": [{"name": "卧室", "dids": ["a", "b", "c"]}]},
    {"id": "2", "name": "乙", "roomlist": []}]
service._api.get_devices_list.return_value = [
    {"did": "a", "home_id": "1"}, {"did": "b", "home_id": 2}, {"did": "d", "home_id": 2}]
service._api.get_shared_devices_list.return_value = [{"did": "c"}, {"did": "e"}]
places = {d.did: (d.home_name, d.room_name) for d in service.list_devices()}
assert places["a"] == places["c"] == ("甲", "卧室")
assert places["b"] == places["d"] == ("乙", "未分配房间")
assert places["e"] == ("未知", "未知")
print("OK")
