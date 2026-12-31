"""各个场景：启动画面、标题、漫画引导、游戏主流程。"""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable, Iterable

import pygame

from .config import (
    BACKGROUND,
    BLACK,
    HEIGHT,
    HELP_FADE_SECONDS,
    MOVE_SECONDS,
    PANEL_GREEN,
    PANEL_ORANGE,
    POPUP_COLOR,
    POPUP_FADE_SECONDS,
    RED,
    SPLASH_SECONDS,
    TITLE_FADE_SECONDS,
    WHITE,
    WIDTH,
)
from .assets import Assets
from .cube import Cube
from .levels import LEVELS, get_level
from .ui import (
    CELL_SIZE,
    Button,
    draw_alpha_rect,
    draw_cube,
    draw_face_map,
    draw_playfield,
)

if TYPE_CHECKING:
    from .app import App


def _now() -> float:
    return pygame.time.get_ticks() / 1000.0


ARROW_KEYS = {
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right",
    pygame.K_UP: "up",
    pygame.K_DOWN: "down",
}

MOVE_VECTORS = {
    "left": (-1, 0),
    "right": (1, 0),
    "up": (0, -1),
    "down": (0, 1),
}

FACE_NAMES = {
    "front": "正",
    "behind": "背",
    "left": "左",
    "right": "右",
    "up": "上",
    "down": "下",
}

# 弹窗中文字出现（也是按钮可以点击）的透明度阈值
_POPUP_TEXT_ALPHA = 180


class Scene:
    def __init__(self, app: "App") -> None:
        self.app = app

    def handle_event(self, event: pygame.event.Event) -> None:
        raise NotImplementedError

    def update(self, dt: float) -> None:
        raise NotImplementedError

    def draw(self, screen: pygame.Surface) -> None:
        raise NotImplementedError


_CREDITS = (
    ("原作者：有思想的不定积分", 60, 10),
    ("改编作者：hyj1230", 60, 90),
    ("注：本作部分图片素材来自ccw的POCO的《超阀》", 45, 170),
    ("如有侵权请告知删除", 45, 250),
)


class SplashScene(Scene):
    """启动时显示 3 秒的制作信息。"""

    def __init__(self, app: "App") -> None:
        super().__init__(app)
        self.elapsed = 0.0

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float) -> None:
        self.elapsed += dt
        if self.elapsed >= SPLASH_SECONDS:
            self.app.show_title()

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BLACK)
        for text, size, y in _CREDITS:
            self.app.assets.draw_text(screen, text, (10, y), size=size, color=WHITE)


class TitleScene(Scene):
    """标题页：开始按钮、作弊确认弹窗和淡出动画。"""

    def __init__(self, app: "App") -> None:
        super().__init__(app)
        assets = app.assets
        self.background = assets.image("background.png")
        self.title_image = assets.image("title.png")
        self.button = Button(
            assets.image("start_button.png"),
            topleft=(616, 253),
            hover_image=assets.image("start_button_hover.png"),
            hover_offset=(-15, -164),
            pixel_mask=True,
        )
        self._enabled = True
        self._popup_open = False
        self._popup_opened_at = 0.0
        self._fade_started_at: float | None = None
        self._cheat = False

    def reset(self) -> None:
        self._enabled = True
        self._popup_open = False
        self._popup_opened_at = 0.0
        self._fade_started_at = None
        self._cheat = False

    @staticmethod
    def _parallax(pos: tuple[int, int]) -> tuple[int, int]:
        return (
            round(-(pos[0] - WIDTH / 2) * 0.03),
            round(-(pos[1] - HEIGHT / 2) * 0.03),
        )

    def _popup_alpha(self) -> int:
        elapsed = _now() - self._popup_opened_at
        return int(min(elapsed / POPUP_FADE_SECONDS, 1.0) * 255)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        if self._fade_started_at is not None:
            return
        if self._popup_open:
            if self._popup_alpha() <= _POPUP_TEXT_ALPHA:
                return
            if pygame.Rect(800, 270, 20, 20).collidepoint(event.pos):
                self._popup_open = False
                self._enabled = True
            elif pygame.Rect(400, 410, 40, 40).collidepoint(event.pos):
                self._choose(True)
            elif pygame.Rect(700, 410, 40, 40).collidepoint(event.pos):
                self._choose(False)
        elif self._enabled and self.button.contains(event.pos, self._parallax(event.pos)):
            self._enabled = False
            self._popup_open = True
            self._popup_opened_at = _now()

    def _choose(self, cheat: bool) -> None:
        self._popup_open = False
        self._enabled = False
        self._cheat = cheat
        self._fade_started_at = _now()

    def update(self, dt: float) -> None:
        if self._fade_started_at is None:
            return
        if _now() - self._fade_started_at > TITLE_FADE_SECONDS:
            self._fade_started_at = None
            self._start_game()

    def _start_game(self) -> None:
        cheat = self._cheat
        npc_ids = range(1, 10) if cheat else (1, 2, 3, 4, 5, 8, 9)
        play = PlayScene(self.app, level=1, cheat=cheat, on_exit=self.app.show_title)
        self.app.change_scene(
            HelpScene(
                self.app,
                npc_ids,
                on_done=lambda: self.app.change_scene(play),
            )
        )

    def draw(self, screen: pygame.Surface) -> None:
        mouse_pos = pygame.mouse.get_pos()
        offset = self._parallax(mouse_pos)
        screen.blit(self.background, (-25 + offset[0], -14 + offset[1]))
        screen.blit(self.title_image, (-56 + offset[0], -75 + offset[1]))
        hovered = self._enabled and self.button.contains(mouse_pos, offset)
        self.button.draw(screen, offset=offset, hovered=hovered)
        if self._popup_open:
            self._draw_popup(screen)
        if self._fade_started_at is not None:
            progress = min(
                (_now() - self._fade_started_at) / TITLE_FADE_SECONDS,
                1.0,
            )
            draw_alpha_rect(
                screen,
                BACKGROUND,
                int(progress * 255),
                pygame.Rect(0, 0, WIDTH, HEIGHT),
            )

    def _draw_popup(self, screen: pygame.Surface) -> None:
        assets = self.app.assets
        alpha = self._popup_alpha()
        draw_alpha_rect(screen, BLACK, 40, pygame.Rect(366, 246, 500, 300), 20)
        draw_alpha_rect(screen, POPUP_COLOR, alpha, pygame.Rect(360, 240, 500, 300), 20)
        if alpha >= _POPUP_TEXT_ALPHA:
            assets.draw_text(screen, "是否开启作弊", (400, 270), size=40)
            assets.draw_text(screen, "是", (400, 410), size=40)
            assets.draw_text(screen, "否", (700, 410), size=40)
            assets.draw_text(screen, "X", (800, 270), size=20, color=RED)


class HelpScene(Scene):
    """漫画式引导：点击继续，点击右上角跳过。"""

    def __init__(
        self,
        app: "App",
        npc_ids: Iterable[int],
        on_done: Callable[[], None],
    ) -> None:
        super().__init__(app)
        self.images = [app.assets.image(f"npc{i}.png") for i in npc_ids]
        self.on_done = on_done
        self.index = 0
        self.fading = False
        self.fade_elapsed = 0.0
        self.skip_rect = pygame.Rect(1000, 350, 75, 75)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        if self.skip_rect.collidepoint(event.pos):
            self.on_done()
        elif not self.fading:
            self.fading = True
            self.fade_elapsed = 0.0

    def update(self, dt: float) -> None:
        if not self.fading:
            return
        self.fade_elapsed += dt
        if self.fade_elapsed < HELP_FADE_SECONDS:
            return
        self.index += 1
        self.fading = False
        self.fade_elapsed = 0.0
        if self.index >= len(self.images):
            self.on_done()

    def draw(self, screen: pygame.Surface) -> None:
        assets = self.app.assets
        draw_alpha_rect(screen, BACKGROUND, 255, pygame.Rect(0, 0, WIDTH, HEIGHT))
        draw_alpha_rect(screen, BLACK, 20, pygame.Rect(0, 300, WIDTH, 200))
        assets.draw_text(screen, "纸中立方", (300, 60), size=150, color=WHITE)
        screen.blit(assets.image("next.png"), (1000, 360))
        assets.draw_text(screen, "点击跳过", (1000, 435), size=20, color=WHITE)
        if self.index >= len(self.images):
            return
        image = self.images[self.index]
        if self.fading:
            progress = min(self.fade_elapsed / HELP_FADE_SECONDS, 1.0)
            image.set_alpha(int(255 * (1.0 - progress)))
        else:
            image.set_alpha(255)
        screen.blit(image, (250, 330))
        image.set_alpha(255)


class PlayScene(Scene):
    """主要游戏场景。"""

    def __init__(
        self,
        app: "App",
        level: int,
        cheat: bool,
        on_exit: Callable[[], None],
    ) -> None:
        super().__init__(app)
        self.cheat = cheat
        self.on_exit = on_exit
        assets = app.assets
        self.again_button = Button(
            assets.image("again.png"),
            topleft=(750, 570),
            hit_rect=pygame.Rect(750, 570, 75, 75),
        )
        self.next_button = Button(
            assets.image("next.png"),
            topleft=(870, 570),
            hit_rect=pygame.Rect(870, 570, 75, 75),
        )
        self.home_button = Button(
            assets.image("home.png"),
            topleft=(990, 570),
            hit_rect=pygame.Rect(990, 570, 75, 75),
        )
        self.finish_again_button = Button(
            assets.image("again.png"),
            topleft=(800, 150),
            hit_rect=pygame.Rect(800, 150, 75, 75),
        )
        self.finish_next_button = Button(
            assets.image("next.png"),
            topleft=(800, 270),
            hit_rect=pygame.Rect(800, 270, 75, 75),
        )
        self.finish_home_button = Button(
            assets.image("home.png"),
            topleft=(800, 390),
            hit_rect=pygame.Rect(800, 390, 75, 75),
        )
        self._move_dir: str | None = None
        self._move_from: Cube | None = None
        self._move_elapsed = 0.0
        self._finish_overlay = False
        self._load_level(level)

    def _load_level(self, level: int) -> None:
        self.level = level
        self.cube = Cube(get_level(level), (0, 0))
        self._move_dir = None
        self._move_from = None
        self._move_elapsed = 0.0
        self._finish_overlay = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._finish_overlay:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.finish_again_button.contains(event.pos):
                    self._load_level(self.level)
                elif self.finish_next_button.contains(event.pos):
                    self._go_next_level()
                elif self.finish_home_button.contains(event.pos):
                    self.on_exit()
            return
        if event.type == pygame.KEYDOWN:
            if self._move_dir is not None:
                return
            direction = ARROW_KEYS.get(event.key)
            if direction is not None:
                self._start_move(direction)
            elif event.key == pygame.K_n:
                self._use_action()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.again_button.contains(event.pos):
                self._load_level(self.level)
            elif self.next_button.contains(event.pos):
                self._go_next_level()
            elif self.home_button.contains(event.pos):
                self.on_exit()

    def _start_move(self, direction: str) -> None:
        old_cube = self.cube
        new_cube = old_cube.clone()
        new_cube.move(direction)
        self._move_from = old_cube
        self._move_dir = direction
        self._move_elapsed = 0.0
        self.cube = new_cube

    def _use_action(self) -> None:
        block = self.cube.block
        if block.kind == "finish":
            self._finish_overlay = True
        elif block.kind == "goto":
            self.cube.teleport()

    def _go_next_level(self) -> None:
        if self.level >= len(LEVELS):
            self.on_exit()
        else:
            self._load_level(self.level + 1)

    def update(self, dt: float) -> None:
        if self._move_dir is None:
            return
        self._move_elapsed += dt
        if self._move_elapsed >= MOVE_SECONDS:
            self._move_dir = None
            self._move_from = None
            self._move_elapsed = 0.0

    def draw(self, screen: pygame.Surface) -> None:
        assets = self.app.assets
        screen.fill(BACKGROUND)
        self._draw_cube(screen, assets)
        draw_playfield(screen)
        self._draw_hud(screen, assets)
        if self._finish_overlay:
            self._draw_finish_overlay(screen, assets)

    def _draw_cube(self, screen: pygame.Surface, assets: Assets) -> None:
        if self._move_dir is None or self._move_from is None:
            draw_cube(screen, self.cube, assets)
            return
        vx, vy = MOVE_VECTORS[self._move_dir]
        progress = min(self._move_elapsed / MOVE_SECONDS, 1.0)
        old_offset = (
            round(-vx * progress * CELL_SIZE),
            round(-vy * progress * CELL_SIZE),
        )
        new_offset = (
            round(vx * (1.0 - progress) * CELL_SIZE),
            round(vy * (1.0 - progress) * CELL_SIZE),
        )
        draw_cube(screen, self._move_from, assets, old_offset)
        draw_cube(screen, self.cube, assets, new_offset)

    def _draw_hud(self, screen: pygame.Surface, assets: Assets) -> None:
        block = self.cube.block
        if block.kind == "goto" and block.target is not None:
            face = FACE_NAMES.get(block.target[0], block.target[0])
            assets.draw_text(
                screen,
                f"提示：按N键可以传送到{face}面",
                (60, 550),
                size=40,
                color=WHITE,
            )
        elif block.kind == "finish":
            assets.draw_text(
                screen,
                "提示：按N键进入下一关",
                (60, 550),
                size=48,
                color=WHITE,
            )
        assets.draw_text(screen, f"第{self.level}关", (60, 60), size=48, color=WHITE)

        draw_alpha_rect(screen, PANEL_ORANGE, 100, pygame.Rect(706, 566, 420, 95), 30)
        draw_alpha_rect(screen, PANEL_ORANGE, 255, pygame.Rect(700, 560, 420, 95), 30)
        self.again_button.draw(screen)
        self.next_button.draw(screen)
        self.home_button.draw(screen)

        draw_alpha_rect(screen, PANEL_GREEN, 100, pygame.Rect(706, 66, 420, 480), 30)
        draw_alpha_rect(screen, PANEL_GREEN, 255, pygame.Rect(700, 60, 420, 480), 30)
        if self.cheat:
            assets.draw_text(screen, "作弊模式专享：", (730, 100), size=36, color=WHITE)
            if self.level == 5:
                draw_face_map(screen, self.cube, assets, 70, 750, 170)
            else:
                draw_face_map(screen, self.cube, assets, 100, 760, 190)
        else:
            self._draw_credits(screen, assets)

    def _draw_credits(self, screen: pygame.Surface, assets: Assets) -> None:
        assets.draw_text(screen, "当前不是作弊模式", (730, 100), color=WHITE)
        assets.draw_text(screen, "所以无法使用", (730, 143), color=WHITE)
        assets.draw_text(screen, "但是可以点个赞支持一下吗？", (730, 186), color=WHITE)
        assets.draw_text(screen, "原作者：", (730, 229), color=WHITE)
        screen.blit(assets.image("friend.png"), (880, 229))
        assets.draw_text(screen, "有思想的不定积分", (880, 339), size=20, color=WHITE)
        assets.draw_text(screen, "改编作者：", (730, 369), color=WHITE)
        assets.draw_text(screen, "hyj1230", (900, 429), size=40, color=WHITE)
        assets.draw_text(
            screen,
            "部分图片素材来源于共创世界POCO的《超阀》",
            (730, 507),
            size=18,
            color=WHITE,
        )

    def _draw_finish_overlay(self, screen: pygame.Surface, assets: Assets) -> None:
        draw_alpha_rect(screen, BLACK, 180, pygame.Rect(200, 100, 800, 400), 30)
        screen.blit(assets.image("success.png"), (200, 15))
        self.finish_again_button.draw(screen)
        self.finish_next_button.draw(screen)
        self.finish_home_button.draw(screen)
