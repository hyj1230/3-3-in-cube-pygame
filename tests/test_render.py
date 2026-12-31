import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

try:
    import pygame
except ImportError:  # 核心逻辑测试不需要 pygame
    pygame = None

from game.config import BACKGROUND, MOVE_SECONDS


@unittest.skipIf(pygame is None, "未安装 pygame，跳过渲染测试")
class PlayfieldMaskTest(unittest.TestCase):
    """回归测试：移动动画时立方体不能从圆形视窗外漏出来。"""

    @classmethod
    def setUpClass(cls):
        from game.app import App
        from game.scenes import PlayScene

        cls.PlayScene = PlayScene
        cls.app = App()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def _gap_points(self):
        points = []
        # 左侧、右侧、顶部、底部这些面板外的区域
        for y in range(0, 674, 10):
            points.extend([(5, y), (25, y), (655, y), (675, y), (695, y)])
        for x in range(0, 700, 10):
            points.extend([(x, 5), (x, 25), (x, 655), (x, 670)])
        return points

    def test_cube_does_not_leak_during_move_animation(self):
        points = self._gap_points()
        for key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
            play = self.PlayScene(self.app, 1, True, lambda: None)
            play.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))
            for progress in (0.0, 0.25, 0.5, 0.75, 0.99):
                play._move_elapsed = MOVE_SECONDS * progress
                play.draw(self.app.screen)
                for x, y in points:
                    color = tuple(self.app.screen.get_at((x, y)))[:3]
                    self.assertEqual(
                        color,
                        BACKGROUND,
                        f"{key} {progress=} 时 ({x},{y}) 漏出了立方体",
                    )


if __name__ == "__main__":
    unittest.main()
