<!-- 截图通过 jsDelivr 外链引用（GitHub 会代理到 camo），以避开 raw.githubusercontent.com 在部分网络下无法访问的问题。 -->

# 纸中立方 (3^3 in cube)

一个用 **Pygame** 实现的立方体解谜小游戏。

你被困在一个立方体的表面：眼前的圆形窗口里只有身边的一小块地，四周的格子会在你走到边缘时翻到相邻面上。在六个面之间辗转，找到终点吧。

> 原作：有思想的不定积分  
> 改编：hyj1230  
> 原仓库：<https://github.com/hyj1230/3-3-in-cube-pygame>

![标题界面](https://gcore.jsdelivr.net/gh/hyj1230/3-3-in-cube-pygame@main/docs/screenshots/title.jpg)

## 游戏截图

| 漫画引导 | 普通模式 |
| --- | --- |
| ![漫画引导](https://gcore.jsdelivr.net/gh/hyj1230/3-3-in-cube-pygame@main/docs/screenshots/guide.jpg) | ![普通模式](https://gcore.jsdelivr.net/gh/hyj1230/3-3-in-cube-pygame@main/docs/screenshots/gameplay.jpg) |
| **作弊模式** | **通关** |
| ![作弊模式](https://gcore.jsdelivr.net/gh/hyj1230/3-3-in-cube-pygame@main/docs/screenshots/gameplay_cheat.jpg) | ![通关](https://gcore.jsdelivr.net/gh/hyj1230/3-3-in-cube-pygame@main/docs/screenshots/finish.jpg) |

## 玩法

- 玩家站在立方体**正面**的某个格子上，用方向键移动。
- 六个面可以是不同大小的网格（比如第 1 关的正面是 2×3，左右面是 2×1）。从某一面的边缘继续走，立方体会整体转动，把相邻面转到正面，玩家从对应的边缘进入新面。
- 画面左侧的圆形视窗只显示玩家周围的 3×3 区域，其余部分被遮住。格子上的两位数字由它在原始立方体上的面编号和坐标算出，**转动立方体不会改变它**，可以当作路标来认路。
- 格子类型：
  - **普通格**：浅绿色，按 `N` 没有反应。
  - **传送格**：浅黄色，站上去后按 `N` 会传送到另一个面（或本面的其他位置）；左下角会提示目标面。
  - **终点格**：浅粉色，站上去后按 `N` 会弹出“成功”面板，可以选择重玩、进入下一关或回标题。
- 底部三个按钮从左到右分别是：**重玩本关**、**下一关**、**回到标题**。通关后的弹窗里也有同样的三个按钮。
- 全部 5 关通过后，在通关面板点“下一关”会回到标题。

### 操作

| 操作 | 按键 |
| --- | --- |
| 移动 | `←` `↑` `→` `↓` |
| 使用传送门 / 在终点过关 | `N` |
| 点击按钮、跳过漫画 | 鼠标左键 |

### 开始流程

1. 启动后会先显示 3 秒制作信息。
2. 在标题页点击“征途”开始。
3. 弹窗询问“是否开启作弊”，选择“是”或“否”。
4. 看一段漫画式引导，点击可继续，右上角可跳过。
5. 进入第 1 关。

### 作弊模式

- 选择“开启作弊”后，右侧绿色面板会显示**当前正面的完整地图**，蓝色方块标出玩家所在位置，方便对照数字认路。
- 选择“不开启作弊”时，右侧显示的是作者信息和致谢。
- 作弊模式下的开场漫画会多两页。

## 运行

环境要求：**Python 3.9 及以上**、**pygame 2.5 及以上**。已在 Python 3.13 + pygame 2.6.1 下验证。

```bash
git clone https://github.com/hyj1230/3-3-in-cube-pygame.git
cd 3-3-in-cube-pygame

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

如果系统上已经装好 pygame，也可以直接运行 `python main.py`。

窗口标题栏会每 0.5 秒刷新一次实时帧率，例如 `纸中立方 (3^3 in cube) (60 FPS)`。

## 测试

核心逻辑（立方体转动、格子编号、传送门、关卡数据、关卡可解性）不依赖 pygame，可以直接运行：

```bash
python -m unittest discover -s tests -v
```

共 18 个核心用例，其中包括用 BFS 验证 5 个关卡都能走到终点。若环境里装了 pygame，还会多运行 1 个渲染回归测试（检查移动动画时立方体不会漏到视窗外面）；没装时该用例会自动跳过。

## 项目结构

```text
.
├── LICENSE                 # MITNC-1.1 许可证
├── main.py                 # 入口
├── requirements.txt
├── game/
│   ├── app.py              # App 主循环与场景切换
│   ├── scenes.py           # 启动、标题、漫画引导、游戏场景
│   ├── assets.py           # 图片 / 字体 / 文本渲染缓存
│   ├── ui.py               # 面板、立方体绘制、按钮控件
│   ├── cube.py             # Cube / Block 规则逻辑（不依赖 pygame）
│   ├── levels.py           # 关卡数据、解析与校验
│   └── config.py           # 窗口、颜色、时间、资源路径
├── assets/
│   ├── fonts/
│   └── images/
├── docs/screenshots/       # README 截图
└── tests/
```

## 添加关卡

关卡写在 `game/levels.py` 的 `_LEVEL_SPECS` 里，每个面是一组字符串（从上到下为行、从左到右为列）：

```python
{
    "front": ("...", "...", ".G."),
    "behind": ("...", ".F.", "..."),
    "left": ("...", "...", "..."),
    "right": ("...", "...", "..."),
    "on": ("...", "...", "..."),
    "under": ("...", "...", "..."),
    "portals": {("front", 1, 2): ("behind", 0, 1)},
}
```

- `.`：普通格；`F`：终点；`G`：传送门。
- 坐标写作 `(x, y)`，即（列, 行）。
- `portals` 的键是 `G` 所在位置，值是传送目标 `(face, x, y)`：
  - 目标面为 `"left"` / `"right"` / `"up"` / `"down"` 时，先向该方向转动一次，再把玩家放到新正面的 `(x, y)`；
  - 目标面为 `"behind"` 时，相当于向上转两次（把背面转到正面）；
  - 目标面为 `"front"` 时不转动。
- 加载时会检查每个面是否为矩形、`G` 是否都有目标、目标方向是否合法；不合法会直接报错。

## 关于这次重构

原版存档：[纸中立方](https://github.com/InverseSkyTeam/ins-creations-archive/tree/main/29968040/python-43910340)

原版约 850 行代码，分布在 `main.py`、`game.py`、`gamedata.py` 三个文件里，流程、绘制和关卡数据耦合在一起。本次重构主要做了：

- 用 `App` + 场景类拆分启动、标题、漫画、游戏流程，去掉层层嵌套的死循环和全局可变状态；
- 把 `Cube` / `Block` 的规则逻辑从绘制中独立出来，可以直接做单元测试；
- 关卡数据改成字符网格，并加了解析和校验，去掉 `eval`、裸 `except`；
- 引入资源管理器，统一缓存图片、字体和文本渲染；图片与字体移到 `assets/`，文件名改为 ASCII；
- 交互改为事件驱动，移动动画改为按时间插值，不再依赖帧率；
- 增加类型标注、绘制工具函数和单元测试。

## 通关参考

<details>
<summary>展开（含剧透）</summary>

方向键到达终点后再按一次 `N`；`N` 表示站在传送门上按 `N`。

- 第 1 关：`→ ↑ ↑`
- 第 2 关：`→ → →`
- 第 3 关：`← ← ← ↓`
- 第 4 关：`→ ↓ ↓`，按 `N`，再 `→`
- 第 5 关：`→ ↓ ↓ ↓`，按 `N`，再 `→ ↓`

</details>

## 素材与致谢

- 原版作者：**有思想的不定积分**
- 原版改编：**hyj1230**
- 部分图片素材来源于共创世界 POCO 的《超阀》。

`assets/images/background_alt.png` 与 `assets/images/title_alt.png` 是旧版留下的备用背景 / 标题图，当前代码没有引用。

## 许可证

本项目源代码和文档采用 **MITNC-1.1（MIT + No Capture License）** 授权，完整条款见 [LICENSE](LICENSE)，协议原文见 [the-shop/mitnc](https://github.com/the-shop/mitnc/blob/v1.1/LICENSE)。

该许可证以 MIT 为基础，但**不是 OSI 认可的开源许可证**，GitHub 会将其标记为 `Other`（source-available）。`NC` 指 **No Capture**，不是 Creative Commons 的非商业（NonCommercial）限制：除 LICENSE 第 2 条定义的被排除方外，商业使用、修改和再分发都是允许的。

`assets/` 中来自原版或共创世界 POCO《超阀》的图片等第三方素材，版权仍归各自原作者所有，不在本项目的 MITNC-1.1 授权范围内。若你是权利人并希望下架相关内容，请联系我。
