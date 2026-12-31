import unittest
from collections import deque

from game.cube import Cube
from game.levels import FACES, LEVELS, get_level


def _state_key(cube: Cube):
    return (
        cube.x,
        cube.y,
        tuple(
            tuple(
                tuple((block.face, block.x, block.y) for block in row)
                for row in cube.faces[face]
            )
            for face in FACES
        ),
    )


class LevelTest(unittest.TestCase):
    def test_all_levels_load(self):
        self.assertEqual(len(LEVELS), 5)
        for number in range(1, 6):
            level = get_level(number)
            self.assertEqual(level.number, number)
            self.assertEqual(set(level.grid), set(FACES))

    def test_each_level_has_exactly_one_finish(self):
        for level in LEVELS:
            finishes = [
                (face, x, y)
                for face in FACES
                for y, row in enumerate(level.grid[face])
                for x, cell in enumerate(row)
                if cell == "F"
            ]
            self.assertEqual(len(finishes), 1, level.number)

    def test_portal_counts(self):
        self.assertEqual([len(level.portals) for level in LEVELS], [0, 0, 1, 1, 3])

    def test_invalid_level_number(self):
        for number in (0, 6):
            with self.assertRaises(ValueError):
                get_level(number)

    def test_every_level_is_solvable(self):
        for level in LEVELS:
            start = Cube(get_level(level.number))
            queue = deque([start])
            seen = {_state_key(start)}
            solved = False
            while queue:
                cube = queue.popleft()
                if cube.block.kind == "finish":
                    solved = True
                    break
                moves = ["left", "right", "up", "down"]
                if cube.block.kind == "goto":
                    moves.append("teleport")
                for move in moves:
                    nxt = cube.clone()
                    if move == "teleport":
                        nxt.teleport()
                    else:
                        nxt.move(move)
                    key = _state_key(nxt)
                    if key not in seen:
                        seen.add(key)
                        queue.append(nxt)
            self.assertTrue(solved, f"第 {level.number} 关无解")


if __name__ == "__main__":
    unittest.main()
