# SPDX-License-Identifier: GPL-3.0-or-later
"""空调工作台。选项值和温度步长均取自当前设备。"""

import qtawesome as qta
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from app.ui.si_theme import SiColors


TITLES = {
    "on": "空调电源", "target-temperature": "设定温度",
    "mode": "运行模式", "fan-level": "风速", "vertical-swing": "上下扫风",
}
OPTIONS = {
    "auto": ("自动", "autorenew"), "cool": ("制冷", "snowflake"),
    "dry": ("除湿", "water"), "heat": ("制热", "weather-sunny"),
    "fan": ("送风", "fan"), "low": ("低风", "fan-speed-1"),
    "medium": ("中风", "fan-speed-2"), "high": ("高风", "fan-speed-3"),
}


def controls_for(detail):
    if not any(part in ("acpartner", "aircondition", "airconditioner", "air-conditioner")
               for part in detail.model.lower().split(".")):
        return {}
    props = {p.name: p for p in detail.props if p.readable and p.writable}
    result = {}
    for name, title in TITLES.items():
        p = props.get(name)
        if not p:
            continue
        if name == "target-temperature":
            if not p.range or len(p.range) != 3 or p.range[2] <= 0:
                continue
        elif name in ("mode", "fan-level"):
            if not p.value_list:
                continue
        elif p.type != "bool":
            continue
        result[name] = title
    return result


class AcSection(QFrame):
    def __init__(self, prop, write):
        super().__init__()
        self.prop = prop
        self.write = write
        self.current = None
        self.setObjectName("propCard")
        self.setStyleSheet(f"""
            QLabel {{background: transparent; color: {SiColors.TEXT_PRIMARY}; font-size: 15px; font-weight: 600;}}
            QPushButton {{background: {SiColors.BTN_HOVER}; color: {SiColors.TEXT_PRIMARY};
                          border: 1px solid transparent; border-radius: 10px; padding: 0; font-size: 13px;}}
            QPushButton:hover {{border-color: {SiColors.THEME};}}
            QPushButton:checked {{background: {SiColors.THEME}; color: {SiColors.ON_THEME_TEXT};}}
            QPushButton:disabled {{color: {SiColors.TEXT_SECONDARY}; background: transparent;}}
        """)
        title = QLabel(prop.desc)
        if prop.value_list and prop.name in ("mode", "fan-level"):
            layout = QVBoxLayout(self)
            layout.setContentsMargins(14, 12, 14, 14)
            layout.addWidget(title)
            grid = QGridLayout()
            grid.setSpacing(5)
            layout.addLayout(grid)
            self._buttons = {}
            for i, item in enumerate(prop.value_list):
                value = item["value"]
                desc = item.get("description") or str(value)
                label, icon = OPTIONS.get(desc.lower().strip(), (item.get("desc_zh_cn") or desc, "tune"))
                btn = self._button(label, icon, lambda _, v=value: self._send(v))
                btn.setCheckable(True)
                self._buttons[value] = btn
                grid.addWidget(btn, i // 5, i % 5)
        else:
            row = QHBoxLayout(self)
            row.setContentsMargins(16, 10, 16, 10)
            row.addWidget(title)
            row.addStretch()
            if prop.name == "target-temperature":
                self.minus = self._button("", "minus", lambda: self._step(-1))
                self.plus = self._button("", "plus", lambda: self._step(1))
                self.minus.setAccessibleName("降低温度")
                self.plus.setAccessibleName("升高温度")
                self.display = QLabel()
                self.display.setAlignment(Qt.AlignCenter)
                self.display.setStyleSheet("font-size: 24px;")
                self.display.setMinimumWidth(80)
                row.addWidget(self.minus)
                row.addWidget(self.display)
                row.addWidget(self.plus)
            else:
                icon = "power" if prop.name == "on" else "swap-vertical"
                self.toggle = self._button("", icon, lambda: self._send(not self.current))
                self.toggle.setMinimumWidth(98)
                self.toggle.setCheckable(True)
                row.addWidget(self.toggle)
        self.refresh_value(None)

    def _button(self, text, icon, callback):
        btn = QPushButton(text)
        btn.setIcon(qta.icon("mdi6." + icon, color=SiColors.TEXT_PRIMARY,
                             color_on=SiColors.ON_THEME_TEXT, color_disabled=SiColors.TEXT_SECONDARY))
        btn.setMinimumSize(40, 40)
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(callback)
        return btn

    def _step(self, direction):
        low, high, step = self.prop.range
        value = round(self.current + direction * step, 6)
        if low <= value <= high:
            self._send(value if self.prop.type == "float" else int(value))

    def _send(self, value):
        previous = self.current
        self.refresh_value(value)
        if previous != value:
            self.write(value)

    def refresh_value(self, value):
        self.current = value
        if self.prop.name == "target-temperature":
            lo, hi, step = self.prop.range
            valid = isinstance(value, (float, int)) and lo <= value <= hi
            self.display.setText(f"{value:g}°C" if valid else "—")
            self.minus.setEnabled(valid and round(value - step, 6) >= lo)
            self.plus.setEnabled(valid and round(value + step, 6) <= hi)
        elif self.prop.name in ("mode", "fan-level"):
            for option, btn in self._buttons.items():
                btn.setChecked(option == value)
        else:
            self.toggle.setEnabled(value is not None)
            self.toggle.setChecked(bool(value))
            self.toggle.setText("未知" if value is None else "已开启" if value else "已关闭")
