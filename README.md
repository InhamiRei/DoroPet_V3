# DoroPet Mac 版

DoroPet 是 macOS 上的 Live2D 桌面伙伴。Doro 会常驻桌面，支持拖拽、缩放、表情动作、边缘吸附、菜单栏控制和 mac 风格主页面设置。

## 功能

- Live2D Doro 显示
- 鼠标拖拽移动
- 鼠标滚轮缩放
- 右键切换表情、随机表情、播放动作
- 左右镜像
- 边缘吸附
- mac 风格主页面
- 托盘显示/隐藏、锁定/解锁、退出

## 环境要求

- Python 3.10+，推荐 Python 3.12
- macOS
- 支持 OpenGL 的桌面环境
- PyQt-Fluent-Widgets 1.11.2（主页面导航和设置卡片组件库）

## 启动

从项目根目录执行：

```bash
cd opendoro
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

如果 macOS 提示 OpenGL 或透明窗口异常，可以尝试：

```bash
QT_MAC_WANTS_LAYER=1 python main.py
```

## 使用方式

- 左键拖拽 Doro 移动位置
- 左键单击 Doro 触发表情或动作
- 左键双击打开主页面
- 滚轮缩放 Doro 大小
- 右键打开快捷菜单
- 主页面可调整模型大小、透明度、镜像、边缘吸附和锁定状态
- 托盘菜单可显示/隐藏、锁定/解锁、退出

## 项目结构

```text
opendoro/
  main.py                  # Mac 版启动入口
  requirements.txt         # 运行依赖
  models/Doro/             # Doro Live2D 模型与表情
  themes/light.qss         # 菜单样式
  themes/main_window.qss   # 主页面窗口壳 QSS
  src/main_window.py       # 主页面窗口逻辑与页面组织
  src/main_window_widgets.py # 主页面复用组件和组件库封装
  src/live2d_view.py       # 桌宠显示、拖拽、表情、动作
  src/splash_screen.py     # 启动画面
  src/resource_utils.py    # 资源路径
  src/core/logger.py       # 简单日志
```

## 主页面 UI

主页面使用 `qfluentwidgets` 作为组件库，左侧导航、设置卡片、滑块、开关和胶囊按钮都基于组件库实现。窗口圆角、侧栏背景和内容区背景这些“窗口壳”样式放在 `themes/main_window.qss`，不再以内联 QSS 写在 Python 方法里。

如果需要微调左侧导航整体位置，可以改 `src/main_window.py` 里的 `NAV_LEFT_MARGIN`；如果需要调整窗口壳颜色、圆角或边框，请改 `themes/main_window.qss`。

Python 文件名统一使用 `snake_case`，例如 `live2d_view.py`、`main_window.py`、`resource_utils.py`。类名仍保留 PascalCase，例如 `Live2DWidget`。

## 说明

这个版本面向 macOS 桌面体验，重点是让 Doro 稳定显示、自然互动，并通过主页面集中管理常用显示和行为设置。
