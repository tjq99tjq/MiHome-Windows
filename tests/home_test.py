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
print("OK")
