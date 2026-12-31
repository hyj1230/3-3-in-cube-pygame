"""应用入口与主循环。"""

from __future__ import annotations

import pygame

from .assets import Assets
from .config import CAPTION, FPS, FPS_DISPLAY_INTERVAL, HEIGHT, WIDTH
from .scenes import Scene, SplashScene, TitleScene


class App:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(CAPTION)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.assets = Assets()
        self.clock = pygame.time.Clock()
        self.running = True
        self._fps_timer = 0.0
        self.title_scene = TitleScene(self)
        self.scene: Scene = SplashScene(self)

    def change_scene(self, scene: Scene) -> None:
        self.scene = scene

    def show_title(self) -> None:
        self.title_scene.reset()
        self.change_scene(self.title_scene)

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    break
                self.scene.handle_event(event)
            if not self.running:
                break
            self.scene.update(dt)
            self.scene.draw(self.screen)
            pygame.display.flip()
            self._update_caption(dt)
        pygame.quit()

    def _update_caption(self, dt: float) -> None:
        """在标题栏的括号里定期显示实时帧率。"""
        self._fps_timer += dt
        if self._fps_timer < FPS_DISPLAY_INTERVAL:
            return
        self._fps_timer = 0.0
        fps = int(round(self.clock.get_fps()))
        pygame.display.set_caption(f"{CAPTION} ({fps} FPS)")
