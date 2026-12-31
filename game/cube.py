"""立方体与格子的核心逻辑，不依赖 pygame，方便单元测试。"""

from __future__ import annotations

from dataclasses import dataclass, field

from .config import CELL_COLORS
from .levels import FACE_INDEX, FACES, FINISH, GOTO, NORMAL, Level

DIRECTIONS = ("left", "right", "up", "down")

KIND_BY_CELL = {
    NORMAL: "normal",
    FINISH: "finish",
    GOTO: "goto",
}


@dataclass(frozen=True)
class Block:
    """一个格子。face/x/y 记录它在原始立方体上的位置，转动后不变。"""

    face: str
    x: int
    y: int
    kind: str = "normal"
    target: tuple[str, int, int] | None = None
    number: str = field(init=False)

    def __post_init__(self) -> None:
        face_number = FACE_INDEX[self.face]
        x1, y1 = self.x + 1, self.y + 1
        tens = (x1 * (face_number + 2) + y1 * face_number) % 10
        ones = (x1 * face_number + y1 * (face_number + 2)) % 10
        object.__setattr__(self, "number", f"{tens}{ones}")

    @property
    def color(self) -> tuple[int, int, int]:
        return CELL_COLORS[self.kind]


def _rotate_matrix(matrix: list[list[Block]], clockwise: bool) -> list[list[Block]]:
    """旋转一个面的格子矩阵。"""
    transposed = [list(row) for row in zip(*matrix)]
    if clockwise:
        return [row[::-1] for row in transposed]
    return transposed[::-1]


# (dx, dy, 到达该邻居要走的步骤)
# 顺序与旧版绘制顺序一致：中心、左、左上、左下、右、右上、右下、上、下
_NEIGHBOR_STEPS = (
    (0, 0, ()),
    (-1, 0, ("left",)),
    (-1, -1, ("left", "up")),
    (-1, 1, ("left", "down")),
    (1, 0, ("right",)),
    (1, -1, ("right", "up")),
    (1, 1, ("right", "down")),
    (0, -1, ("up",)),
    (0, 1, ("down",)),
)


class Cube:
    """六个面组成的立方体，以及玩家在正面上的坐标。"""

    def __init__(self, level: Level, start: tuple[int, int] = (0, 0)) -> None:
        self.level = level
        self.faces: dict[str, list[list[Block]]] = {
            face: [
                [self._make_block(level, face, x, y, cell)
                 for x, cell in enumerate(row)]
                for y, row in enumerate(level.grid[face])
            ]
            for face in FACES
        }
        self.x, self.y = start

    @staticmethod
    def _make_block(level: Level, face: str, x: int, y: int, cell: str) -> Block:
        kind = KIND_BY_CELL[cell]
        target = level.portals[(face, x, y)] if kind == "goto" else None
        return Block(face=face, x=x, y=y, kind=kind, target=target)

    @property
    def block(self) -> Block:
        """玩家当前所在格子。"""
        return self.faces["front"][self.y][self.x]

    def clone(self) -> "Cube":
        """复制一份立方的朝向与位置；格子对象本身可共享。"""
        copy = object.__new__(Cube)
        copy.level = self.level
        copy.faces = {
            face: [row[:] for row in rows]
            for face, rows in self.faces.items()
        }
        copy.x, copy.y = self.x, self.y
        return copy

    def move(self, direction: str) -> None:
        """向一个方向走一格；越过边缘时自动转到相邻面。"""
        if direction == "left":
            self.x -= 1
        elif direction == "right":
            self.x += 1
        elif direction == "up":
            self.y -= 1
        elif direction == "down":
            self.y += 1
        else:
            raise ValueError(f"未知方向：{direction}")

        if self.y >= len(self.faces["front"]):
            self.rotate(direction)
            self.y = 0
        if self.y < 0:
            self.rotate(direction)
            self.y = len(self.faces["front"]) - 1
        if self.x >= len(self.faces["front"][self.y]):
            self.rotate(direction)
            self.x = 0
        if self.x < 0:
            self.rotate(direction)
            self.x = len(self.faces["front"][self.y]) - 1

    def rotate(self, direction: str) -> None:
        """把立方体整体转动一格，使相邻面转到正面。"""
        faces = self.faces
        if direction == "left":
            faces["right"], faces["front"], faces["left"], faces["behind"] = (
                faces["front"], faces["left"], faces["behind"], faces["right"]
            )
            faces["on"] = _rotate_matrix(faces["on"], clockwise=False)
            faces["under"] = _rotate_matrix(faces["under"], clockwise=True)
        elif direction == "right":
            faces["front"], faces["left"], faces["behind"], faces["right"] = (
                faces["right"], faces["front"], faces["left"], faces["behind"]
            )
            faces["on"] = _rotate_matrix(faces["on"], clockwise=True)
            faces["under"] = _rotate_matrix(faces["under"], clockwise=False)
        elif direction == "up":
            faces["front"], faces["on"], faces["behind"], faces["under"] = (
                faces["on"], faces["behind"], faces["under"], faces["front"]
            )
            faces["left"] = _rotate_matrix(faces["left"], clockwise=True)
            faces["right"] = _rotate_matrix(faces["right"], clockwise=False)
        elif direction == "down":
            faces["on"], faces["behind"], faces["under"], faces["front"] = (
                faces["front"], faces["on"], faces["behind"], faces["under"]
            )
            faces["left"] = _rotate_matrix(faces["left"], clockwise=False)
            faces["right"] = _rotate_matrix(faces["right"], clockwise=True)
        else:
            raise ValueError(f"未知方向：{direction}")

    def teleport(self) -> bool:
        """使用当前格子的传送门；成功返回 True。"""
        target = self.block.target
        if self.block.kind != "goto" or target is None:
            return False
        face, x, y = target
        if face == "behind":
            self.rotate("up")
            self.rotate("up")
        elif face != "front":
            self.rotate(face)
        self.x, self.y = x, y
        return True

    def neighborhood(self) -> list[tuple[int, int, Block]]:
        """返回玩家周围 3x3 的格子，越过边缘的格子会落到相邻面上。

        计算期间会临时转动立方体，结束后恢复原有朝向与位置。
        """
        saved_x, saved_y = self.x, self.y
        saved_faces = dict(self.faces)
        result: list[tuple[int, int, Block]] = []
        try:
            for dx, dy, steps in _NEIGHBOR_STEPS:
                self.x, self.y = saved_x, saved_y
                self.faces = dict(saved_faces)
                for step in steps:
                    self.move(step)
                result.append((dx, dy, self.block))
        finally:
            self.x, self.y = saved_x, saved_y
            self.faces = saved_faces
        return result
