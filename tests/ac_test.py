# SPDX-License-Identifier: GPL-3.0-or-later
"""空调工作台回归测试，所有读写均使用模拟设备。"""

import os
from unittest.mock import Mock

from tests._isolate import isolate

isolate()
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from app.core import workbench_store
from app.core.models import DeviceDetail, PropInfo
from app.ui.workbench_panel import WorkbenchPanel
from app.ui.ac_controls import controls_for


class Jobs:
    def submit(self, fn, on_success, on_error):
        try:
            value = fn()
        except Exception as exc:
            on_error(exc)
        else:
            on_success(value)


def options(*names):
    return [{"value": i, "description": name} for i, name in enumerate(names)]


def check(model, minimum):
    props = [
        PropInfo("on", "Power", "bool", True, True),
        PropInfo("target-temperature", "Target", "int", True, True, (minimum, 30, 1)),
        PropInfo("mode", "Mode", "int", True, True,
                 value_list=options("Auto", "Cool", "Dry", "Heat", "Fan")),
        PropInfo("fan-level", "Fan", "int", True, True,
                 value_list=options("Auto", "Low", "Medium", "High")),
        PropInfo("vertical-swing", "Swing", "bool", True, True),
        PropInfo("electric-power", "功率", "float", True, False),
    ]
    detail = DeviceDetail(model, "空调", model, props, [])
    service = Mock()
    service.device_detail.return_value = detail
    service.read_props.return_value = {
        "on": True, "target-temperature": minimum, "mode": 3,
        "fan-level": 1, "vertical-swing": False, "electric-power": 0,
    }
    if minimum == 16:
        workbench_store.save(model, ["on", "electric-power"])
    panel = WorkbenchPanel(service, Jobs())
    panel.show_device(model)
    items = panel._sections
    assert list(items) == [p.name for p in props[:6 if minimum == 16 else 5]]
    temp = items["target-temperature"]
    temp.minus.click()
    items["mode"]._buttons[3].click()
    service.write_prop.assert_not_called()
    temp.plus.click()
    service.write_prop.assert_called_once_with(model, "target-temperature", minimum + 1)
    temp.refresh_value(30)
    assert not temp.plus.isEnabled()
    temp.minus.click()
    service.write_prop.assert_called_with(model, "target-temperature", 29)
    for key, code, label in [("mode", 1, "制冷"), ("fan-level", 3, "高风")]:
        button = items[key]._buttons[code]
        assert button.text() == label
        button.click()
        assert button.isChecked()
        service.write_prop.assert_called_with(model, key, code)
    items["vertical-swing"].toggle.click()
    service.write_prop.assert_called_with(model, "vertical-swing", True)
    items["on"].toggle.click()
    service.write_prop.assert_called_with(model, "on", False)
    service.write_prop.side_effect = RuntimeError("模拟失败")
    service.read_prop.return_value = 30
    panel._show_error = Mock()
    temp.minus.click()
    panel._show_error.assert_called_once()
    assert temp.current == 30
    panel._on_delete("mode")
    panel.show_device(model, online=False)
    assert "mode" not in items and not items["on"].toggle.isEnabled()
    props[2].writable = False
    assert "mode" not in controls_for(detail)
    detail.model = "example.fan.v1"
    assert not controls_for(detail)


if __name__ == "__main__":
    app = QApplication([])
    check("lumi.acpartner.v1", 17)
    check("lumi.acpartner.mcn02", 16)
    print("AC OK")
