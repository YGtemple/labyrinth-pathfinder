# labyrinth-pathfinder 仓库说明文档

> 一句话简介：Python/pygame 双模式迷宫游戏与五种寻路算法可视化对比平台 · 本科毕业设计

> 本说明基于对该仓库 `main` 分支全部文件的实际逐文件读取整理而成。

## 〇、关于"仓库大小为 0"的核实结论

任务背景提示该仓库体积约为 0KB。经实际调用 GitHub contents 接口列根目录核实：**该仓库并非空仓库，main 分支下存在完整的 Python/pygame 工程**（根目录 18 个文件 + docs/、screenshots/、tests/ 三个子目录，合计约 28 个条目）。所谓"0KB"应为 GitHub 仓库元信息里的显示/统计口径问题，与实际文件内容不符。仓库默认分支 main 内容完整、可正常读取，不存在"空仓库/空分支/有提交无文件"的情况。

## 一、项目概述与定位

《迷踪：寻路者》（Labyrinth Pathfinder）是一个**本科毕业设计**作品，基于 **Python 3.12 + pygame 2.6** 实现的**双模式 2D 迷宫游戏**：

- **模式一·实时闯关游戏**：玩家在递归回溯法生成的迷宫里找钥匙、躲避由 A* 节流追击的敌人、持钥抵达出口，共三关（15×15 → 21×21 → 25×25）；
- **模式二·寻路算法实验台**：在同一迷宫上并排运行 BFS / Dijkstra / A*-曼哈顿 / A*-欧几里得 / 贪心最佳优先共 **5 种算法**，逐帧播放搜索前沿扩散，并把探索节点数、路径长度、耗时、是否最优等指标导出为可复现 CSV。

工程**零外部美术/音频资源**：全部画面用 `pygame.draw` 图元程序化绘制，音效为方波合成，因此可在无显示器的 `SDL_VIDEODRIVER=dummy` 无头环境完成冒烟测试与实验复现。

- 许可证：MIT（LICENSE 中版权署名仍为占位符 `<Your Name>`）
- 规模：约 13 个源文件、1480–1520 行 Python；仓库还含一份 70KB 毕业论文与 3 张截图。

## 二、技术栈与依赖

- **语言/引擎**：Python 3.12、pygame 2.6（`requirements.txt` 仅 `pygame==2.6.1` 一项依赖）；
- **标准库**：`heapq`（优先队列）、`deque`（BFS 队列）、`dataclasses`、`random.Random`（种子注入）、`csv`、`json`、`time.perf_counter_ns`；
- **算法**：递归回溯迷宫生成（含 10% 环路打通变体）、BFS、Dijkstra、A*（曼哈顿/欧几里得两种可容许启发）、贪心最佳优先；
- **架构**：面向对象 + 有限状态机（FSM）状态栈（7 个状态）；`algorithms.py` 与 `maze.py` 为不依赖 pygame 显示层的纯计算模块，可独立单测。

## 三、完整目录结构

```
labyrinth-pathfinder/
├── main.py                 # CLI 入口，环境引导（1395）
├── settings.py             # 全部可调常量（2155）
├── geom.py                 # 格点↔像素纯算术换算（689）
├── game.py                 # pygame 初始化、状态栈、主循环（3276）
├── states.py               # 7 个 FSM 状态（11899，最大源文件）
├── maze.py                 # 递归回溯生成 + 环路打通（3949）
├── algorithms.py           # BFS/Dijkstra/A*/Greedy 纯算法（4219）
├── player.py               # Actor 基类 + Player（3046）
├── enemy.py                # Enemy（A* 节流追击）+ StaticItem（1688）
├── experiment.py           # ExperimentRunner 一次跑完 + 切片播放 + CSV（1942）
├── hud.py                  # 全部文字/画面绘制（7283）
├── save.py                 # JSON 存档 + 损坏回退默认值（889）
├── audio.py                 # 程序化方波音效，mixer 失败静默降级（1345）
├── requirements.txt        # 仅 pygame==2.6.1（14）
├── benchmark_results.csv   # 45 组离线基准数据（2048）
├── .gitignore              # 忽略 __pycache__/savegame.json/结果CSV/.venv（63）
├── LICENSE                 # MIT（1068）
├── README.md               # 项目说明（5728）
├── docs/
│   └── 毕业设计论文.md        # 本科毕业论文，简体中文（70546）
├── screenshots/
│   ├── 01_menu.png         # 主菜单截图（19297，二进制）
│   ├── 02_gameplay.png     # 实机游玩截图（9451，二进制）
│   └── 03_experiment.png   # 算法实验对比截图（26174，二进制）
└── tests/
    ├── __init__.py         # 空文件（0 字节）
    ├── selfcheck.py        # 离线断言自检（4329）
    └── make_screenshots.py # 无头重新生成截图（1788）
```

## 四、核心模块/关键文件解读

### 运行与架构层
- **`main.py`**：argparse 解析 `--seed/--headless/--seconds/--smoke/--experiment/--csv`；headless/smoke 时强制 `SDL_VIDEODRIVER=dummy`，音频默认 dummy；构造 `Game` 并 `run()`。
- **`game.py`**：`Game` 类持有 screen/clock/state_stack/save_data；主循环按 `dt=clock.tick(FPS)/1000` 驱动，事件只派发给栈顶状态，但所有状态都会被 draw（暂停叠加）；experiment 模式在构造时即跑完算法、导出一帧 CSV 后退出；退出前无条件再存一次盘。
- **`states.py`（7 状态 FSM）**：`MenuState`（菜单，E 进实验/Q 退出）、`LevelIntroState`（"STAGE N" 标题卡 1.5 秒）、`PlayState`（核心：生成迷宫、布敌人/宝箱/钥匙/出口、读键盘或无头随机走、触发拾取/被抓/过关/超时、二值雾战）、`PauseState`（半透明遮罩，栈式暂停）、`LevelClearState`（过关延时 2 秒进下一关）、`GameOverState`（HP=0/TIME UP/通关 YOU WIN，R 重开/Esc 回菜单）、`ExperimentState`（固定 21×21 迷宫，逐帧切片染色播放，数字键 1–5 聚焦单算法、0 恢复全览）。
- **`settings.py`**：640×640 窗口、HUD 高 60、GRID_MAX=25、FPS=60；`CELL` 由 `(SCREEN_H-HUD_H)//GRID_MAX` 派生（=23）；定义三关 `LEVELS` 配置（尺寸/敌人数/宝箱/道具/是否雾战/环路比例）、五算法颜色、计分规则（宝箱+100/钥匙+200/过关+500/时间奖励）。

### 算法与迷宫层
- **`algorithms.py`**：纯 Python、不 import pygame。统一返回 `PathResult(path, explored, metrics)`。`_bfs`（队列按层扩展，无权图最优）、`_dijkstra`（优先队列按 g 扩展）、`_astar`（按 f=g+h，支持 manhattan/euclidean 两种可容许启发）、`_greedy`（只按 h 排序，`optimal` 恒为 False）。`find_path(grid,start,goal,algo)` 按字符串分派，并统计 nodes_explored/path_len/optimal。
- **`maze.py`**：`Maze` 类要求宽高为奇数，用栈式递归回溯生成完美迷宫（任两点路径唯一）；`carve_loops(ratio)` 只打通"恰好把水平或垂直两通路格隔开"的墙（排除十字墙），按概率加环；`deepest_cell(start)` 用 BFS 求距起点最远的通路格（钥匙落点，替代早期错误的"曼哈顿最远"）。

### 实体与交互层
- **`player.py`**：`Actor` 基类管格点坐标 `cell` 与浮点像素 `pixel`，`queue_move`/`move_to` 做撞墙判定，`update` 用线性补间把格点移动插值为平滑像素运动；`Player` 增加 HP=3、钥匙、无敌帧、道具倒计时、0.16 秒移动冷却（加速道具冷却减半且补间时长 ×0.7）。
- **`enemy.py`**：`Enemy` 继承 Actor，用 A*-Manhattan 追击，采用"节流重算"（无路径/玩家换格且距上次≥0.2 秒/兜底每 0.5 秒才重算）；玩家用隐身道具时敌人丢弃路径停止追击；`StaticItem` 为宝箱/钥匙/出口的位置标记。
- **`hud.py`**：全部绘制，因 pygame 默认/Arial 字体无中文字形，UI 一律英文；含迷宫墙路绘制、雾战暗化、玩家（无敌时闪烁）/敌人圆点、钥匙/出口/宝箱、HUD 顶栏（LV/HP/分数/钥匙/剩余时间/道具）、实验迷宫染色与右侧算法统计面板、菜单与遮罩。
- **`save.py`**：`savegame.json` 存最高分/总局数/音效开关；加载时与 DEFAULTS 浅合并，捕获文件缺失与 JSON 损坏，回退默认值不崩溃。
- **`audio.py`**：22050Hz 单声道方波合成四种音效（pickup/hit/stageclear/key），`mixer.init` 失败时 `_mixer=None`，所有 `play` 静默跳过。

### 实验与数据层
- **`experiment.py`**：`ExperimentRunner.run_all()` 一次性跑完 5 种算法并用 `time.perf_counter_ns` 测单次耗时（避免边算边播污染计时）；`explored_up_to(algo,frame)` 每帧切 5 个探索格用于动画；`export_csv` 输出固定列 schema（algo,maze_width,maze_height,seed,start,goal,nodes_explored,path_length,elapsed_us,is_optimal）。
- **`benchmark_results.csv`**：45 组实测数据（3 档迷宫 15/21/25 × 3 个种子 42/100/256 × 5 算法）。关键结论：完美迷宫（15/21）上五算法路径长度完全相同（验证生成树路径唯一性），差异只在搜索代价；25×25 带 10% 环路后，BFS/Dijkstra/A* 仍最优（均值约 49 步），而贪心平均路径恶化到约 78 步（非最优），但其探索节点最少、耗时最短。

### 测试与文档
- **`tests/selfcheck.py`**：8 条离线断言——同种子迷宫确定性、三档尺寸边界与端点通路、5 算法路径连通且逐格相邻、完美迷宫上 A* 探索节点 ≤ BFS（容差+2）且路径等长、贪心探索 ≤ BFS、carve_loops 比例落在 3%–20%、deepest_cell 返回通路格、损坏/缺失存档回退默认。
- **`tests/make_screenshots.py`**：dummy 驱动下构造 Game 并分别截菜单/游玩/实验三张图存到 screenshots/。
- **`docs/毕业设计论文.md`**：完整本科毕业论文（中英文摘要 + 七章 + 参考文献 + 致谢）。内容涵盖选题背景与国内外 12 个开源 Python 游戏仓库调研、相关技术（Python/pygame/OOP/FSM/四种寻路算法理论/递归回溯与完美迷宫性质）、需求分析（11 条功能需求、14 个用例）、总体设计（模块依赖 mermaid 图、7 状态机流转图、类图、JSON 存档结构）、逐模块详细实现（含关键代码片段）、系统测试（31 条用例全通过）与 45 组实验数据分析（三结论：完美迷宫路径唯一、环路暴露贪心非最优、A* 在效率与最优间取平衡）、总结展望。论文中引用了三张结果图 `docs/figures/fig1_nodes_explored.png`、`fig2_path_length.png`、`fig3_elapsed_us.png`，但**实际仓库 docs/ 下并无 figures 目录，这三张图未入库**。

## 五、运行 / 使用方式

```bash
python3 -m pip install -r requirements.txt        # 安装 pygame==2.6.1
python main.py                                     # 正常游玩
python main.py --seed 42                           # 固定种子可复现
SDL_VIDEODRIVER=dummy python main.py --smoke      # 无头 1 秒冒烟
SDL_VIDEODRIVER=dummy python main.py --headless --seconds 10
SDL_VIDEODRIVER=dummy python main.py --experiment --seed 42 --csv out.csv
SDL_VIDEODRIVER=dummy python -m tests.selfcheck   # 离线自检
python tests/make_screenshots.py                   # 重新生成截图
```

操作：WASD/方向键移动，Enter/Space 开始，P/Esc 暂停，M 切音效，R 重开，E 菜单进实验模式，实验中 1–5 聚焦某算法、0 显示全部路径，Q 回菜单。

## 六、适用场景与项目特点

- **适用**：数据结构/寻路算法教学演示（BFS vs Dijkstra vs A* vs 贪心的搜索代价与最优性直观对比）、pygame 游戏工程分层与 FSM 组织的范本、本科毕设参考；
- **特点**：
  - "游戏可玩性 + 算法实验严谨性"双模式合一，同一份 A* 代码既驱动敌人追击又用于实验对比，无第二份拷贝；
  - 可复现性优先：种子注入 + CSV 自包含列 + 无头 dummy 驱动，实验数据固定种子逐字节一致；
  - 纯计算模块与显示层解耦（algorithms/maze 不 import pygame），可独立单测；
  - 零外部资源、无素材版权风险；论文明确声明全部算法依 CLRS 教科书独立实现，仅参考若干开源项目的架构/视觉概念，未拷贝源码，不构成上游 fork。

## 七、读取情况小结

- 已读取文本文件：**21 个**（根目录 18 个：`.gitignore`、`LICENSE`、`README.md`、`algorithms.py`、`audio.py`、`benchmark_results.csv`、`enemy.py`、`experiment.py`、`game.py`、`geom.py`、`hud.py`、`main.py`、`maze.py`、`player.py`、`requirements.txt`、`save.py`、`settings.py`、`states.py`；`docs/毕业设计论文.md`；`tests/selfcheck.py`、`tests/make_screenshots.py`。另 `tests/__init__.py` 为 0 字节空文件，无需读取内容）；
- 二进制文件：**3 个**（均为 PNG 截图，未读正文）：
  - `screenshots/01_menu.png`（19297 字节）——主菜单
  - `screenshots/02_gameplay.png`（9451 字节）——实机游玩
  - `screenshots/03_experiment.png`（26174 字节）——算法实验对比；
- 目录树条目总数：**28 个**（根目录 18 文件 + 3 目录；docs/ 1 文件；screenshots/ 3 文件；tests/ 3 文件）；
- 未能读取/缺失：论文引用的 `docs/figures/fig1~3.png` 未在仓库中找到（docs/ 下无 figures 目录），其余文件均已读取。
