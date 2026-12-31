"""底层绘制工具与按钮控件。"""

from __future__ import annotations

import pygame

from .config import (
    BACKGROUND,
    BLACK,
    CELL_BORDER,
    HEIGHT,
    PLAYFIELD,
    WIDTH,
)
from .assets import Assets
from .cube import Cube

CELL_SIZE = 200
CUBE_ORIGIN = (250, 250)

_PLAYFIELD_SIZE = 600
_PLAYFIELD_TOPLEFT = (50, 50)
_PLAYFIELD_CENTER = (350, 350)
_PLAYFIELD_HOLE_RADIUS = 150
_PLAYFIELD_RADIUS = 30

_panel_cache: dict[tuple, pygame.Surface] = {}
_playfield_overlay: pygame.Surface | None = None


def _rounded_surface(
    color: tuple[int, int, int],
    size: tuple[int, int],
    radius: int,
) -> pygame.Surface:
    key = (color, tuple(size), radius)
    surface = _panel_cache.get(key)
    if surface is None:
        surface = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surface, color, surface.get_rect(), border_radius=radius)
        _panel_cache[key] = surface
    return surface


def draw_alpha_rect(
    target: pygame.Surface,
    color: tuple[int, int, int],
    alpha: int,
    rect: pygame.Rect,
    radius: int = 0,
) -> None:
    """在 target 上绘制半透明圆角矩形，rect 使用屏幕坐标。"""
    surface = _rounded_surface(color, rect.size, radius)
    surface.set_alpha(alpha)
    target.blit(surface, rect.topleft)
    surface.set_alpha(255)


def draw_playfield(target: pygame.Surface) -> None:
    """用整屏遮罩盖住立方体，只留下左侧面板的圆形视窗。

    移动动画时立方体会被平移，若遮罩只覆盖面板区域，格子会从面板外“漏”出来，
    所以这里用整屏大小绘制：面板外是背景色，面板内是青色，视窗内透明。
    """
    global _playfield_overlay
    if _playfield_overlay is None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(BACKGROUND)
        pygame.draw.rect(
            overlay,
            PLAYFIELD,
            pygame.Rect(_PLAYFIELD_TOPLEFT, (_PLAYFIELD_SIZE, _PLAYFIELD_SIZE)),
            border_radius=_PLAYFIELD_RADIUS,
        )
        # 用全透明颜色在面板上擦出圆形视窗
        pygame.draw.circle(overlay, (0, 0, 0, 0), _PLAYFIELD_CENTER, _PLAYFIELD_HOLE_RADIUS)
        _playfield_overlay = overlay
    target.blit(_playfield_overlay, (0, 0))


def draw_cube(
    target: pygame.Surface,
    cube: Cube,
    assets: Assets,
    offset: tuple[int, int] = (0, 0),
) -> None:
    """绘制玩家周围 3x3 的格子。"""
    for dx, dy, block in cube.neighborhood():
        rect = pygame.Rect(
            CUBE_ORIGIN[0] + dx * CELL_SIZE + offset[0],
            CUBE_ORIGIN[1] + dy * CELL_SIZE + offset[1],
            CELL_SIZE,
            CELL_SIZE,
        )
        pygame.draw.rect(target, block.color, rect)
        pygame.draw.rect(target, CELL_BORDER, rect, 1)
        assets.draw_text(
            target,
            block.number,
            (rect.centerx - 35, rect.centery - 30),
            size=60,
        )


def draw_face_map(
    target: pygame.Surface,
    cube: Cube,
    assets: Assets,
    cell_size: int,
    left: int,
    top: int,
) -> None:
    """绘制当前正面整面的俯视图（作弊模式用）。"""
    rows = cube.faces["front"]
    for y, row in enumerate(rows):
        for x, block in enumerate(row):
            rect = pygame.Rect(
                left + x * cell_size,
                top + y * cell_size,
                cell_size,
                cell_size,
            )
            points = [rect.topleft, rect.topright, rect.bottomright, rect.bottomleft]
            pygame.draw.polygon(target, block.color, points)
            pygame.draw.aalines(target, BLACK, True, points)
            assets.draw_text(
                target,
                block.number,
                (
                    rect.x + (cell_size - 35) // 2,
                    rect.y + (cell_size - 30) // 2,
                ),
                size=30,
            )
            if x == cube.x and y == cube.y:
                pygame.draw.rect(
                    target,
                    BACKGROUND,
                    pygame.Rect(rect.x + 20, rect.y + 20, cell_size - 40, cell_size - 40),
                )


class Button:
    """图片按钮；可选像素级碰撞与悬停图。"""

    def __init__(
        self,
        image: pygame.Surface,
        topleft: tuple[int, int],
        *,
        hit_rect: pygame.Rect | None = None,
        hover_image: pygame.Surface | None = None,
        hover_offset: tuple[int, int] = (0, 0),
        pixel_mask: bool = False,
    ) -> None:
        self.image = image
        self.hover_image = hover_image
        self.topleft = topleft
        self.hover_offset = hover_offset
        self.rect = hit_rect if hit_rect is not None else image.get_rect(topleft=topleft)
        self.mask = pygame.mask.from_surface(image) if pixel_mask else None

    def contains(self, pos: tuple[int, int], offset: tuple[int, int] = (0, 0)) -> bool:
        rect = self.rect.move(offset)
        if not rect.collidepoint(pos):
            return False
        if self.mask is None:
            return True
        return bool(self.mask.get_at((pos[0] - rect.x, pos[1] - rect.y)))

    def draw(
        self,
        target: pygame.Surface,
        offset: tuple[int, int] = (0, 0),
        hovered: bool = False,
    ) -> None:
        if hovered and self.hover_image is not None:
            target.blit(
                self.hover_image,
                (
                    self.topleft[0] + offset[0] + self.hover_offset[0],
                    self.topleft[1] + offset[1] + self.hover_offset[1],
                ),
            )
        else:
            target.blit(
                self.image,
                (self.topleft[0] + offset[0], self.topleft[1] + offset[1]),
            )
