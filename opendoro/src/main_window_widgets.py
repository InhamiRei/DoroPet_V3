import contextlib
import io
from typing import Callable, Iterable, Optional

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QPainter, QPen
from PyQt5.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

with contextlib.redirect_stdout(io.StringIO()):
    from qfluentwidgets import (
        BodyLabel,
        FluentIcon as FIF,
        NavigationInterface,
        PillPushButton,
        PushButton,
        ScrollArea,
        SettingCard,
        SettingCardGroup,
        Slider,
        SubtitleLabel,
        SwitchButton,
    )

__all__ = [
    "ControlSettingCard",
    "FIF",
    "NavigationInterface",
    "PushButton",
    "ScrollArea",
    "SliderSettingControl",
    "SubtitleLabel",
    "ValuePill",
    "WindowDot",
    "create_setting_group",
    "create_switch",
]


class WindowDot(QWidget):
    """macOS 风格红黄绿窗口按钮。"""

    clicked = pyqtSignal()

    def __init__(self, color, border, icon_type="close", parent=None):
        super().__init__(parent)
        self.color = color
        self.border = border
        self.icon_type = icon_type
        self.is_pressed = False
        self._hovered = False
        self.setFixedSize(16, 16)
        self.setCursor(Qt.PointingHandCursor)
        self.setMouseTracking(True)
        self.setAttribute(Qt.WA_Hover, True)

    def enterEvent(self, event):
        """鼠标移入时让三个窗口按钮一起显示 hover 图标。"""
        self._set_sibling_hovered(True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        """鼠标移出后隐藏窗口按钮里的 hover 图标。"""
        self._set_sibling_hovered(False)
        super().leaveEvent(event)

    def paintEvent(self, event):
        """绘制圆点和 hover 状态下的 macOS 控制图标。"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(self.border), 0.6))

        fill = QColor(self.color)
        if self.is_pressed:
            fill = fill.darker(108)
        painter.setBrush(fill)
        painter.drawEllipse(1, 1, 14, 14)

        if self._hovered:
            icon_color = "#4d0000" if self.icon_type == "close" else "#1a1a00"
            if self.icon_type == "maximize":
                icon_color = "#003300"
            pen = QPen(QColor(icon_color), 1.2)
            pen.setCapStyle(Qt.RoundCap)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)

            cx, cy = 8, 8
            if self.icon_type == "close":
                painter.drawLine(cx - 3, cy - 3, cx + 3, cy + 3)
                painter.drawLine(cx + 3, cy - 3, cx - 3, cy + 3)
            elif self.icon_type == "minimize":
                painter.drawLine(cx - 3, cy, cx + 3, cy)
            elif self.icon_type == "maximize":
                painter.drawLine(cx - 3, cy, cx + 3, cy)
                painter.drawLine(cx, cy - 3, cx, cy + 3)

    def mousePressEvent(self, event):
        """记录按下状态，用于给按钮一点即时反馈。"""
        if event.button() == Qt.LeftButton:
            self.is_pressed = True
            self.update()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        """鼠标在按钮内释放时触发 clicked 信号。"""
        if event.button() == Qt.LeftButton:
            was_pressed = self.is_pressed
            self.is_pressed = False
            self.update()
            if was_pressed and self.rect().contains(event.pos()):
                self.clicked.emit()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _set_sibling_hovered(self, hovered: bool):
        """同步同组红黄绿按钮的 hover 状态。"""
        parent = self.parentWidget()
        if not parent:
            return
        for child in parent.findChildren(WindowDot):
            child._hovered = hovered
            child.update()


class ValuePill(PillPushButton):
    """用于设置项右侧的只读胶囊值。"""

    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self.setText(text)
        self.setCursor(Qt.ArrowCursor)
        self.setFocusPolicy(Qt.NoFocus)
        self.setFixedHeight(30)


class ControlSettingCard(SettingCard):
    """带右侧控件的 qfluentwidgets 设置卡片。"""

    def __init__(self, icon, title: str, content: str = "", control: Optional[QWidget] = None, parent=None):
        super().__init__(icon, title, content, parent)
        if control is not None:
            self.hBoxLayout.addWidget(control, 0, Qt.AlignRight | Qt.AlignVCenter)
            self.hBoxLayout.addSpacing(16)


class SliderSettingControl(QWidget):
    """设置卡片右侧的滑块和值标签组合。"""

    def __init__(
        self,
        value: int,
        minimum: int,
        maximum: int,
        on_changed: Callable[[int, BodyLabel], None],
        parent=None,
    ):
        super().__init__(parent)
        self.value_label = BodyLabel(self)
        self.slider = Slider(Qt.Horizontal, self)
        self.slider.setRange(minimum, maximum)
        self.slider.setValue(max(minimum, min(maximum, value)))
        self.slider.setFixedWidth(184)
        self.slider.setThemeColor("#c9785b", "#c9785b")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        layout.addWidget(self.slider)
        layout.addWidget(self.value_label)

        self.value_label.setFixedWidth(46)
        self._update_label(self.slider.value())
        self.slider.valueChanged.connect(lambda val: self._handle_changed(val, on_changed))

    def setValue(self, value: int):
        """外部需要重置滑块时统一走组件自己的 setValue。"""
        self.slider.setValue(value)

    def _handle_changed(self, value: int, on_changed: Callable[[int, BodyLabel], None]):
        """同步显示值，再把真实业务回调交回主窗口。"""
        self._update_label(value)
        on_changed(value, self.value_label)

    def _update_label(self, value: int):
        """把滑块整数值显示为百分比。"""
        self.value_label.setText(f"{value}%")


def create_switch(checked: bool, on_changed: Callable[[bool], None], parent=None) -> SwitchButton:
    """创建无文字开关，让卡片文案保持在左侧描述区。"""
    switch = SwitchButton(parent)
    switch.setOnText("")
    switch.setOffText("")
    switch.setChecked(bool(checked))
    switch.checkedChanged.connect(on_changed)
    return switch


def create_setting_group(
    layout: QVBoxLayout,
    title: str,
    cards: Iterable[SettingCard],
    width: int,
    parent=None,
) -> SettingCardGroup:
    """创建设置分组并添加到页面布局。"""
    group = SettingCardGroup(title, parent)
    group.setFixedWidth(width)
    for card in cards:
        group.addSettingCard(card)
    layout.addWidget(group)
    layout.addSpacing(28)
    return group
