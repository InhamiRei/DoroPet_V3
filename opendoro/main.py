import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.live2d_view import Live2DWidget
from src.main_window import DoroMainWindow
from src.resource_utils import resource_path
from src.core.logger import setup_logger
from src.splash_screen import SplashScreen
from PyQt5.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QAction
from PyQt5.QtGui import QIcon

# Initialize Logger
logger = setup_logger()


def setup_tray_icon(app, widget, open_main_page):
  """设置系统托盘"""
  tray_icon = QSystemTrayIcon(app)

  # 尝试加载图标
  icon_path = resource_path("data/icons/app.png")
  if not os.path.exists(icon_path):
    icon_path = resource_path("data/icons/orange.ico")

  if os.path.exists(icon_path):
    tray_icon.setIcon(QIcon(icon_path))
  else:
    logger.warning("Tray icon not found.")

  # 托盘菜单
  tray_menu = QMenu()

  action_main = QAction("打开主页面", app)
  action_main.triggered.connect(open_main_page)
  tray_menu.addAction(action_main)

  tray_menu.addSeparator()

  # === 宠物控制区 ===
  # 显示/隐藏桌宠
  action_toggle = QAction("显示/隐藏桌宠", app)
  def toggle_pet():
    if widget.isVisible():
      widget.hide()
    else:
      widget.show()
      widget.activateWindow()
  action_toggle.triggered.connect(toggle_pet)
  tray_menu.addAction(action_toggle)

  # 锁定/解锁
  action_lock = QAction("锁定/解锁", app)
  action_lock.setCheckable(True)
  action_lock.setChecked(False)
  def toggle_lock(checked):
    widget.set_locked(checked)
  action_lock.triggered.connect(toggle_lock)
  tray_menu.addAction(action_lock)

  tray_menu.addSeparator()

  # 退出程序
  action_quit = QAction("退出", app)
  action_quit.triggered.connect(app.quit)
  tray_menu.addAction(action_quit)

  tray_icon.setContextMenu(tray_menu)
  tray_icon.show()

  return tray_icon


def main():
  app = QApplication(sys.argv)

  # 显示启动画面
  splash = SplashScreen()
  splash.show()
  app.processEvents()

  logger.info("Application started.")

  icon_path = resource_path("data/icons/app.png")
  if os.path.exists(icon_path):
    app.setWindowIcon(QIcon(icon_path))

  app.setQuitOnLastWindowClosed(False)

  # 加载样式表
  qss_path = resource_path("themes/light.qss")
  if os.path.exists(qss_path):
    try:
      with open(qss_path, "r", encoding="utf-8") as f:
        app.setStyleSheet(f.read())
      logger.info(f"Loaded stylesheet: {qss_path}")
    except Exception as e:
      logger.error(f"Failed to load stylesheet: {e}")

  logger.info("Initializing Live2DWidget...")
  splash.set_status("正在加载Live2D模型...")

  default_model_path = resource_path("models/Doro/Doro.model3.json")
  w = Live2DWidget(path=default_model_path)
  w.show()

  main_window = None

  def open_main_page():
    nonlocal main_window
    if main_window is None:
      main_window = DoroMainWindow(w)
    if main_window.isMinimized():
      main_window.showNormal()
    main_window.show()
    main_window.raise_()
    main_window.activateWindow()

  w.open_main_page = open_main_page

  tray_icon = setup_tray_icon(app, w, open_main_page)

  w.talk("欢迎回来！")

  splash.close_splash()
  logger.info("Splash screen closed")

  sys.exit(app.exec())

if __name__ == '__main__':
  main()
