<div align="right">

[English](README.md) · **[简体中文](README.zh-CN.md)**

</div>

# labyrinth-pathfinder

一个可以玩的迷宫游戏，同时把五种寻路算法实现出来，让它们互相比。

<sub>Python · Pygame</sub>

---

## 这是什么

一边是可玩的迷宫，一边是解同一个迷宫的几种算法——差别因此不再是抽象概念，而是能看见的东西。

实现了五种：

| 算法 | 特点 |
|---|---|
| BFS 广度优先 | 保证最短路径，向四周均匀铺开 |
| DFS 深度优先 | 一头扎到底，找到得快，但不保证短 |
| Dijkstra | 保证最短路径，能处理带权格子 |
| A\* | 保证最短路径，靠启发式往目标方向收 |
| 贪心最佳优先 | 最快，但不保证最优 |

## 为什么仓库里要放实测数据

`benchmark_results.csv` 里是跑出来的结果，不是估的。意义在于——教科书上说的复杂度差异，其实有一个能直接看见的形状：

- BFS 和 DFS 访问的格子数相近，但跑出来的路径长度差很多
- 同一张地图上，A\* 比 Dijkstra 更早到达，展开的格子更少
- 贪心最快，而且有时候是错的

自己跑一遍会覆盖这个文件——每个数字都是这份代码在这台机器上跑出来的。

## 目录

```
algorithms.py         五种搜索的实现
maze.py               迷宫生成与格子拓扑
geom.py               坐标辅助
player.py             玩家移动
enemy.py              巡逻行为
hud.py                界面显示
states.py             菜单 / 游戏 / 暂停 / 结算状态
game.py               主循环装配
save.py               存档与读档
settings.py           常量
experiment.py         基准测试脚本
benchmark_results.csv 实测输出
tests/
screenshots/
```

## 运行

```bash
pip install pygame
python main.py
```

重跑基准测试：

```bash
python experiment.py
```

## 一点说明

游戏循环和基准测试共用 `algorithms.py`，所以测的就是玩家实际经历的代码——不是为写论文另写的简化版。

## 许可证

MIT —— 见 [LICENSE](LICENSE)。
