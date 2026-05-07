from PyQt5.QtCore import QSettings, Qt
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.main_window_widgets import (
    FIF,
    ControlSettingCard,
    NavigationInterface,
    PushButton,
    ScrollArea,
    SliderSettingControl,
    SubtitleLabel,
    ValuePill,
    WindowDot,
    create_setting_group,
    create_switch,
)
from src.resource_utils import resource_path

SIDEBAR_WIDTH = 292
CONTENT_WIDTH = 672
# qfluentwidgets 的卡片边框较浅，右侧保留一点绘制空间，避免看起来被裁掉。
CONTENT_RIGHT_GUTTER = 18
CONTENT_VIEW_WIDTH = CONTENT_WIDTH + CONTENT_RIGHT_GUTTER
WINDOW_RADIUS = 18
SHADOW_MARGIN = 16
NAV_LEFT_MARGIN = 13


class DoroMainWindow(QWidget):
    """DoroPet Mac 版主页面，窗口壳自定义，页面控件使用 qfluentwidgets。"""

    def __init__(self, live2d_widget, parent=None):
        super().__init__(parent)
        self.live2d_widget = live2d_widget
        self.settings = QSettings("DoroPet", "Settings")
        self.nav_routes = []
        self.nav_items = []
        self.page_layouts = []
        self.content_widgets = []
        self.scale_control = None
        self._drag_offset = None

        self.setWindowTitle("DoroPet")
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(1248 + SHADOW_MARGIN * 2, 900 + SHADOW_MARGIN * 2)
        self.setMinimumSize(1040 + SHADOW_MARGIN * 2, 700 + SHADOW_MARGIN * 2)
        self.setObjectName("mainWindow")

        self._init_ui()
        self._apply_style()
        self._sync_content_heights()
        self._refresh_page_margins()
        self._center_on_screen()

    def _init_ui(self):
        """搭建窗口框架、左侧导航和右侧页面栈。"""
        wrapper = QVBoxLayout(self)
        wrapper.setContentsMargins(SHADOW_MARGIN, SHADOW_MARGIN, SHADOW_MARGIN, SHADOW_MARGIN)
        wrapper.setSpacing(0)

        self._inner = QFrame(self)
        self._inner.setObjectName("innerContainer")
        wrapper.addWidget(self._inner)
        self._add_shadow(self._inner)

        root = QHBoxLayout(self._inner)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.stack = QStackedWidget(self._inner)
        root.addWidget(self._create_sidebar())
        root.addWidget(self.stack, 1)

        self._register_pages()
        self._switch_page(0)

    def _add_shadow(self, widget):
        """给主窗口内部容器添加轻量阴影。"""
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(34)
        shadow.setColor(QColor(0, 0, 0, 44))
        shadow.setOffset(0, 5)
        widget.setGraphicsEffect(shadow)

    def _create_sidebar(self):
        """创建左侧栏，包括 macOS 窗口按钮和 qfluentwidgets 导航。"""
        sidebar = QFrame(self._inner)
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(SIDEBAR_WIDTH)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(0, 0, 0, 0)
        side_layout.setSpacing(0)
        self._add_window_chrome(side_layout, sidebar)
        self._add_navigation(side_layout, sidebar)
        return sidebar

    def _add_window_chrome(self, side_layout, sidebar):
        """添加红黄绿窗口按钮区域。"""
        chrome = QWidget(sidebar)
        chrome.setFixedHeight(48)
        chrome_layout = QHBoxLayout(chrome)
        chrome_layout.setContentsMargins(18, 14, 14, 0)
        chrome_layout.setSpacing(9)

        close_dot = WindowDot("#ff5f57", "#e0443e", "close", chrome)
        min_dot = WindowDot("#febc2e", "#dea123", "minimize", chrome)
        zoom_dot = WindowDot("#28c840", "#1cac2b", "maximize", chrome)
        close_dot.clicked.connect(self.close)
        min_dot.clicked.connect(self.showMinimized)
        zoom_dot.clicked.connect(self._toggle_zoom)

        chrome_layout.addWidget(close_dot)
        chrome_layout.addWidget(min_dot)
        chrome_layout.addWidget(zoom_dot)
        chrome_layout.addStretch(1)
        side_layout.addWidget(chrome)
        side_layout.addSpacing(4)

    def _add_navigation(self, side_layout, sidebar):
        """创建组件库导航容器，导航项在 _register_pages 中注册。"""
        nav_container = QWidget(sidebar)
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(NAV_LEFT_MARGIN, 0, 12, 0)
        nav_layout.setSpacing(0)

        self.navigation = NavigationInterface(
            nav_container,
            showMenuButton=False,
            showReturnButton=False,
            collapsible=False,
        )
        self.navigation.setObjectName("mainNavigation")
        self.navigation.setAcrylicEnabled(False)
        self.navigation.setIndicatorAnimationEnabled(False)
        self.navigation.setFixedWidth(SIDEBAR_WIDTH - NAV_LEFT_MARGIN - 12)

        nav_layout.addWidget(self.navigation, 0, Qt.AlignTop)
        nav_layout.addStretch(1)
        side_layout.addWidget(nav_container, 1)

    def _register_pages(self):
        """把页面加入 QStackedWidget，并同步注册左侧导航项。"""
        pages = [
            ("常规", "general", FIF.SETTING, self._general_page()),
            ("外观", "appearance", FIF.BRUSH, self._appearance_page()),
            ("行为", "behavior", FIF.MIX_VOLUMES, self._behavior_page()),
            ("显示设置", "display", FIF.VIEW, self._display_page()),
            ("关于", "about", FIF.INFO, self._about_page()),
        ]

        for index, (name, route, icon, page) in enumerate(pages):
            item = self.navigation.addItem(
                routeKey=route,
                icon=icon,
                text=name,
                onClick=lambda _=False, i=index: self._switch_page(i),
            )
            item.setFixedWidth(SIDEBAR_WIDTH - NAV_LEFT_MARGIN - 24)
            item.setLightTextColor("#4f4e4b")
            item.setDarkTextColor("#f2f2f2")
            item.setIndicatorColor("#77736f", "#b8b3ad")
            self.nav_routes.append(route)
            self.nav_items.append(item)
            self.stack.addWidget(page)

    def _switch_page(self, index):
        """切换右侧页面，并同步 qfluentwidgets 导航选中态。"""
        self.stack.setCurrentIndex(index)
        if 0 <= index < len(self.nav_routes):
            self.navigation.setCurrentItem(self.nav_routes[index])

    def _page(self, title):
        """创建一个带标题和滚动区域的通用内容页。"""
        page = QWidget(self)
        page.setObjectName("contentPage")
        outer = QVBoxLayout(page)
        outer.setSpacing(0)
        self.page_layouts.append(outer)

        scroll = ScrollArea(page)
        scroll.setObjectName("pageScroll")
        scroll.setWidgetResizable(False)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        inner = QWidget()
        inner.setObjectName("pageInner")
        inner.setFixedWidth(CONTENT_VIEW_WIDTH)
        self.content_widgets.append(inner)

        body = QVBoxLayout(inner)
        body.setContentsMargins(0, 0, CONTENT_RIGHT_GUTTER, 0)
        body.setSpacing(0)

        title_label = SubtitleLabel(inner)
        title_label.setText(title)
        body.addWidget(title_label)
        body.addSpacing(44)
        scroll.setWidget(inner)
        outer.addWidget(scroll, 1)
        return page, body

    def _general_page(self):
        """常规页：展示 Mac 版 Doro 的运行状态和本地设置说明。"""
        page, body = self._page("常规")
        create_setting_group(
            body,
            "运行",
            [
                self._value_card(FIF.APPLICATION, "版本", "面向 macOS 桌面的 Live2D Doro。", "Mac"),
                self._value_card(FIF.MENU, "菜单栏", "主页面关闭后，Doro 仍可从 macOS 菜单栏打开。", "已启用"),
            ],
            CONTENT_WIDTH,
            self,
        )
        create_setting_group(
            body,
            "本地设置",
            [
                self._value_card(FIF.SAVE, "设置保存", "尺寸、透明度、镜像和吸附状态会保存在 macOS 本地设置里。", "自动"),
            ],
            CONTENT_WIDTH,
            self,
        )
        return page

    def _appearance_page(self):
        """外观页：使用组件库滑块和开关调整桌宠显示。"""
        page, body = self._page("外观")
        self.scale_control = self._slider_control("scale", 50, 140, 100, self._set_scale)
        opacity_control = self._slider_control("window_opacity", 20, 100, 100, self._set_opacity)
        mirror_switch = create_switch(
            self.live2d_widget.is_mirrored,
            lambda checked: self.live2d_widget.toggle_mirror(checked),
            self,
        )

        create_setting_group(
            body,
            "显示",
            [
                ControlSettingCard(FIF.ZOOM, "模型大小", "调小或放大桌面上的 Doro。", self.scale_control, self),
                ControlSettingCard(FIF.TRANSPARENT, "透明度", "调整 Doro 窗口透明度。", opacity_control, self),
                ControlSettingCard(FIF.ROTATE, "左右镜像", "反转 Doro 的朝向。", mirror_switch, self),
            ],
            CONTENT_WIDTH,
            self,
        )
        create_setting_group(
            body,
            "窗口",
            [
                self._value_card(FIF.LAYOUT, "主页面尺寸", "默认使用和 Codex 设置页接近的宽屏比例。", "1240 x 900"),
                self._value_card(FIF.PALETTE, "视觉风格", "浅色侧栏、组件库设置卡片和 macOS 风格窗口按钮。", "Fluent"),
            ],
            CONTENT_WIDTH,
            self,
        )
        return page

    def _behavior_page(self):
        """行为页：管理拖拽吸附、锁定和尺寸重置。"""
        page, body = self._page("行为")
        dock_switch = create_switch(
            self.live2d_widget.edge_docking_enabled,
            lambda checked: self.live2d_widget.toggle_edge_docking(checked),
            self,
        )
        locked_switch = create_switch(
            self.live2d_widget.is_locked,
            lambda checked: self.live2d_widget.set_locked(checked),
            self,
        )
        reset_btn = PushButton(self)
        reset_btn.setText("重置")
        reset_btn.clicked.connect(self._reset_scale)

        create_setting_group(
            body,
            "交互",
            [
                ControlSettingCard(FIF.BACK_TO_WINDOW, "边缘吸附", "拖到屏幕边缘时自动收起一部分。", dock_switch, self),
                ControlSettingCard(FIF.PIN, "锁定位置", "锁定后 Doro 不再响应拖拽，需要在托盘或主页面解锁。", locked_switch, self),
                ControlSettingCard(FIF.SYNC, "恢复默认尺寸", "把 Doro 恢复为默认显示大小。", reset_btn, self),
            ],
            CONTENT_WIDTH,
            self,
        )
        return page

    def _display_page(self):
        """显示设置页：管理桌宠窗口可见性和显示方式。"""
        page, body = self._page("显示设置")
        visible_switch = create_switch(
            True,
            lambda checked: self.live2d_widget.show() if checked else self.live2d_widget.hide(),
            self,
        )
        create_setting_group(
            body,
            "桌宠显示",
            [
                ControlSettingCard(FIF.VIEW, "显示状态", "主窗口关闭后，Doro 仍会留在桌面。", visible_switch, self),
                self._value_card(FIF.ZOOM, "缩放方式", "使用百分比缩放，不改变模型资源文件。", "百分比"),
                self._value_card(FIF.MENU, "右键菜单", "可切换表情、播放动作、打开主页面和退出。", "可用"),
            ],
            CONTENT_WIDTH,
            self,
        )
        return page

    def _about_page(self):
        """关于页：介绍 Mac 版 Doro 当前提供的桌面功能。"""
        page, body = self._page("关于")
        create_setting_group(
            body,
            "Mac 版 Doro",
            [
                ControlSettingCard(FIF.ACCEPT, "桌面陪伴", "Live2D Doro 会常驻桌面，支持拖拽、缩放、透明度和左右镜像。", None, self),
                ControlSettingCard(FIF.EMOJI_TAB_SYMBOLS, "互动动作", "单击可触发表情或动作，右键菜单可切换表情和播放动作。", None, self),
                ControlSettingCard(FIF.FOLDER, "本地设置", "模型大小、透明度、镜像、吸附和锁定状态会保存在本机。", None, self),
            ],
            CONTENT_WIDTH,
            self,
        )
        return page

    def _value_card(self, icon, title: str, content: str, value: str):
        """创建右侧带只读值胶囊的设置卡片。"""
        return ControlSettingCard(icon, title, content, ValuePill(value, self), self)

    def _slider_control(self, key: str, min_value: int, max_value: int, default_value: int, callback):
        """从本地设置读取滑块初始值，并创建组件库滑块控件。"""
        value = self.settings.value(key, default_value, type=int)
        return SliderSettingControl(value, min_value, max_value, callback, self)

    def _set_scale(self, value, label):
        """保存并应用 Live2D 模型缩放比例。"""
        self.settings.setValue("scale", int(value))
        self.settings.sync()
        self.live2d_widget.set_scale_percent(int(value))
        if label is not None:
            label.setText(f"{value}%")

    def _set_opacity(self, value, label):
        """应用 Live2D 窗口透明度。"""
        self.live2d_widget.set_window_opacity_percent(int(value))
        if label is not None:
            label.setText(f"{value}%")

    def _reset_scale(self):
        """把模型大小滑块和 Live2D 实际尺寸一起恢复到 100%。"""
        if self.scale_control is not None:
            self.scale_control.setValue(100)
        else:
            self._set_scale(100, None)

    def _toggle_zoom(self):
        """切换主页面最大化状态。"""
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def _sync_content_heights(self):
        """让不可横向滚动的内容容器拥有正确的固定高度。"""
        for widget in self.content_widgets:
            layout = widget.layout()
            if layout is not None:
                layout.activate()
            widget.setFixedHeight(max(1, widget.sizeHint().height()))

    def _refresh_page_margins(self):
        """窗口尺寸变化时保持右侧内容在可用空间里水平居中。"""
        content_space = max(0, self.width() - SIDEBAR_WIDTH - SHADOW_MARGIN * 2)
        left = max(36, (content_space - CONTENT_VIEW_WIDTH) // 2)
        right = max(0, content_space - left - CONTENT_VIEW_WIDTH)
        for layout in self.page_layouts:
            layout.setContentsMargins(left, 62, right, 0)

    def resizeEvent(self, event):
        """响应窗口大小变化，刷新右侧页面边距。"""
        super().resizeEvent(event)
        self._refresh_page_margins()

    def mousePressEvent(self, event):
        """在顶部空白区域按下鼠标时开始拖拽无边框窗口。"""
        hit_child = self.childAt(event.pos())
        if isinstance(hit_child, WindowDot):
            super().mousePressEvent(event)
            return
        if event.button() == Qt.LeftButton and event.y() < (52 + SHADOW_MARGIN):
            self._drag_offset = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """拖拽过程中移动无边框窗口。"""
        if self._drag_offset is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self._drag_offset)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """鼠标释放后结束窗口拖拽。"""
        self._drag_offset = None
        super().mouseReleaseEvent(event)

    def _center_on_screen(self):
        """首次打开主页面时，把窗口放到当前主屏幕中央。"""
        screen = QApplication.primaryScreen()
        if not screen:
            return
        geo = screen.availableGeometry()
        self.move(geo.center().x() - self.width() // 2, geo.center().y() - self.height() // 2)

    def _apply_style(self):
        """从 QSS 文件加载主窗口壳样式，避免把样式塞进 Python 代码。"""
        qss_path = resource_path("themes/main_window.qss")
        try:
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        except OSError:
            self.setStyleSheet("")
