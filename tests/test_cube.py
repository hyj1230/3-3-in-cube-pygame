import unittest

from game.cube import Block, Cube
from game.levels import get_level


def snapshot(cube: Cube):
    return {
        face: [
            [(block.face, block.x, block.y, block.kind, block.target, block.number)
             for block in row]
            for row in rows
        ]
        for face, rows in cube.faces.items()
    }


class BlockTest(unittest.TestCase):
    def test_numbers_match_original_labels(self):
        # 与初代实现一致的编号，可在旧版关卡 1 的正面验证
        self.assertEqual(Block("front", 0, 0).number, "44")
        self.assertEqual(Block("front", 1, 1).number, "88")
        self.assertEqual(Block("front", 2, 1).number, "19")

    def test_color_by_kind(self):
        self.assertEqual(Block("front", 0, 0, "normal").color, (127, 255, 212))
        self.assertEqual(Block("front", 0, 0, "goto").color, (255, 250, 205))
        self.assertEqual(Block("front", 0, 0, "finish").color, (255, 228, 225))


class CubeMoveTest(unittest.TestCase):
    def test_crossing_left_edge_changes_face(self):
        cube = Cube(get_level(1))
        cube.move("left")
        self.assertEqual(cube.block.face, "left")
        self.assertEqual((cube.x, cube.y), (0, 0))

    def test_crossing_right_edge_changes_face(self):
        cube = Cube(get_level(1))
        for _ in range(3):
            cube.move("right")
        self.assertEqual(cube.block.face, "right")
        self.assertEqual((cube.x, cube.y), (0, 0))

    def test_crossing_top_edge_changes_face(self):
        cube = Cube(get_level(1))
        cube.move("up")
        self.assertEqual(cube.block.face, "on")

    def test_crossing_bottom_edge_changes_face(self):
        cube = Cube(get_level(1))
        cube.move("down")
        cube.move("down")
        self.assertEqual(cube.block.face, "under")
        self.assertEqual((cube.x, cube.y), (0, 0))

    def test_looping_around_cube_returns_to_start(self):
        # 均匀 3x3 的关卡 4：横向绕一圈 12 步，纵向绕一圈 12 步
        for direction, steps in (("left", 12), ("up", 12)):
            cube = Cube(get_level(4))
            before = snapshot(cube)
            for _ in range(steps):
                cube.move(direction)
            self.assertEqual(snapshot(cube), before)


class CubeRotateTest(unittest.TestCase):
    def test_four_rotations_restore_cube(self):
        for direction in ("left", "right", "up", "down"):
            cube = Cube(get_level(1))
            before = snapshot(cube)
            for _ in range(4):
                cube.rotate(direction)
            self.assertEqual(snapshot(cube), before, direction)

    def test_rotation_and_inverse_cancel(self):
        for first, second in (("left", "right"), ("up", "down")):
            cube = Cube(get_level(1))
            before = snapshot(cube)
            cube.rotate(first)
            cube.rotate(second)
            self.assertEqual(snapshot(cube), before)


class CubeTeleportTest(unittest.TestCase):
    def test_teleport_moves_to_target_cell(self):
        cube = Cube(get_level(3))
        cube.move("right")
        cube.move("down")
        self.assertEqual(cube.block.kind, "goto")
        self.assertTrue(cube.teleport())
        # 背面的 (0, 1) 格子，旋转后正面的 (0, 1) 位置
        self.assertEqual((cube.x, cube.y), (0, 1))
        self.assertEqual(
            (cube.block.face, cube.block.x, cube.block.y),
            ("behind", 0, 1),
        )
        self.assertEqual(cube.block.kind, "normal")

    def test_teleport_on_normal_cell_does_nothing(self):
        cube = Cube(get_level(1))
        before = snapshot(cube)
        self.assertFalse(cube.teleport())
        self.assertEqual(snapshot(cube), before)


class CubeMiscTest(unittest.TestCase):
    def test_neighborhood_has_nine_cells_and_restores_state(self):
        cube = Cube(get_level(1))
        before = snapshot(cube)
        cells = cube.neighborhood()
        self.assertEqual(len(cells), 9)
        self.assertEqual(snapshot(cube), before)
        self.assertEqual(
            [block for dx, dy, block in cells if (dx, dy) == (0, 0)][0],
            cube.block,
        )
        left_cube = cube.clone()
        left_cube.move("left")
        self.assertEqual(
            [block for dx, dy, block in cells if (dx, dy) == (-1, 0)][0],
            left_cube.block,
        )

    def test_clone_is_independent(self):
        cube = Cube(get_level(1))
        before = snapshot(cube)
        clone = cube.clone()
        for _ in range(3):
            clone.move("right")
        self.assertEqual(snapshot(cube), before)
        self.assertNotEqual(snapshot(clone), before)


if __name__ == "__main__":
    unittest.main()
