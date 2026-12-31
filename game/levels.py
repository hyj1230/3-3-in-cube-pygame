"""关卡数据与校验。

每个面用字符网格描述（从上到下为行、从左到右为列）：

    '.'  普通格子
    'F'  终点
    'G'  传送门，目标写在 portals 里

坐标 (x, y) 表示（列, 行），与 Cube 中的坐标一致。
传送门目标 ``(face, x, y)`` 与旧版含义保持一致：

    face 为 'left' / 'right' / 'up' / 'down' 时，先把对应方向转到正面；
    face 为 'behind' 时，把背面转到正面（相当于向上转两次）；
    face 为 'front' 时不转动。
    之后把玩家放到新正面的 (x, y)。
"""

from __future__ import annotations

from dataclasses import dataclass

FACES = ("front", "behind", "left", "right", "on", "under")
# 每个面的固定编号，用于生成格子上的两位数字
FACE_INDEX = {face: i + 1 for i, face in enumerate(FACES)}

NORMAL = "."
FINISH = "F"
GOTO = "G"
VALID_CELLS = frozenset({NORMAL, FINISH, GOTO})

PORTAL_TARGETS = frozenset({"front", "behind", "left", "right", "up", "down"})


@dataclass(frozen=True)
class Level:
    number: int
    grid: dict[str, tuple[str, ...]]
    portals: dict[tuple[str, int, int], tuple[str, int, int]]


# 面的排列：正、背、左、右、上、下
_LEVEL_SPECS = (
    {
        "front": ("...", "..."),
        "behind": ("...", ".F."),
        "left": (".", "."),
        "right": (".", "."),
        "on": ("...",),
        "under": ("...",),
    },
    {
        "front": ("..", ".."),
        "behind": ("..", ".."),
        "left": ("..", ".."),
        "right": (".F", ".."),
        "on": ("..", ".."),
        "under": ("..", ".."),
    },
    {
        "front": ("..", ".G"),
        "behind": ("..", ".F"),
        "left": ("..", ".."),
        "right": ("..", ".."),
        "on": ("..", ".."),
        "under": ("..", ".."),
        "portals": {("front", 1, 1): ("behind", 0, 1)},
    },
    {
        "front": ("...", "...", ".G."),
        "behind": ("...", ".F.", "..."),
        "left": ("...", "...", "..."),
        "right": ("...", "...", "..."),
        "on": ("...", "...", "..."),
        "under": ("...", "...", "..."),
        "portals": {("front", 1, 2): ("behind", 0, 1)},
    },
    {
        "front": (".....", ".....", ".G...", ".G...", ".G..."),
        "behind": (".....", ".....", ".F...", ".....", "....."),
        "left": (".....", ".....", ".....", ".....", "....."),
        "right": (".....", ".....", ".....", ".....", "....."),
        "on": (".....", ".....", ".....", ".....", "....."),
        "under": (".....", ".....", ".....", ".....", "....."),
        "portals": {
            ("front", 1, 2): ("right", 0, 0),
            ("front", 1, 3): ("behind", 0, 1),
            ("front", 1, 4): ("up", 0, 0),
        },
    },
)


def _parse(number: int, spec: dict) -> Level:
    grid: dict[str, tuple[str, ...]] = {}
    for face in FACES:
        rows = tuple(spec[face])
        if not rows:
            raise ValueError(f"第 {number} 关的 {face} 面没有行")
        width = len(rows[0])
        if width == 0:
            raise ValueError(f"第 {number} 关的 {face} 面没有列")
        for row in rows:
            if len(row) != width:
                raise ValueError(f"第 {number} 关的 {face} 面各行长度不一致")
            invalid = set(row) - VALID_CELLS
            if invalid:
                raise ValueError(f"第 {number} 关的 {face} 面含未知格子：{invalid}")
        grid[face] = rows

    portals = {
        (face, x, y): tuple(target)
        for (face, x, y), target in spec.get("portals", {}).items()
    }
    for face, x, y in portals:
        if grid[face][y][x] != GOTO:
            raise ValueError(f"第 {number} 关的传送门 {face}({x},{y}) 不是 G")
    for target in portals.values():
        face, x, y = target
        if face not in PORTAL_TARGETS:
            raise ValueError(f"第 {number} 关的传送门目标方向非法：{face}")
        if face == "front":
            continue
        # 转向后目标坐标落在新的正面；其形状取决于转向，这里只做粗略范围检查
        if x < 0 or y < 0:
            raise ValueError(f"第 {number} 关的传送门目标坐标非法：{(x, y)}")

    goto_cells = {
        (face, x, y)
        for face in FACES
        for y, row in enumerate(grid[face])
        for x, cell in enumerate(row)
        if cell == GOTO
    }
    if goto_cells != set(portals):
        raise ValueError(f"第 {number} 关的 G 与 portals 不匹配")

    return Level(number=number, grid=grid, portals=portals)


LEVELS: tuple[Level, ...] = tuple(
    _parse(i + 1, spec) for i, spec in enumerate(_LEVEL_SPECS)
)


def get_level(number: int) -> Level:
    """按 1 起始的关卡号取关卡数据。"""
    if not 1 <= number <= len(LEVELS):
        raise ValueError(f"关卡号必须在 1..{len(LEVELS)} 之间，收到 {number}")
    return LEVELS[number - 1]
