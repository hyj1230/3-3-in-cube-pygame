"""全局配置：窗口参数、颜色、资源路径与时间常量。"""

from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
IMAGE_DIR = ASSETS_DIR / "images"
FONT_PATH = ASSETS_DIR / "fonts" / "FangZhengDaLiTi.ttf"

WIDTH = 1200
HEIGHT = 674
FPS = 60
CAPTION = "纸中立方 (3^3 in cube)"

# 时间（秒）
SPLASH_SECONDS = 3.0
TITLE_FADE_SECONDS = 2.0
HELP_FADE_SECONDS = 0.4
POPUP_FADE_SECONDS = 0.5
MOVE_SECONDS = 0.12
FPS_DISPLAY_INTERVAL = 0.5

# 颜色
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BACKGROUND = (29, 83, 187)
PLAYFIELD = (63, 187, 208)
PANEL_GREEN = (59, 196, 177)
PANEL_ORANGE = (252, 175, 123)
POPUP_COLOR = (88, 88, 91)
CELL_BORDER = (88, 88, 91)

CELL_COLORS = {
    "normal": (127, 255, 212),
    "goto": (255, 250, 205),
    "finish": (255, 228, 225),
}
