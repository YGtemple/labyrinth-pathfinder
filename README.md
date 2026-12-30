# 迷宫寻路与算法可视化

我把迷宫游戏和寻路算法放在同一套界面里，用逐步探索和路径回放观察不同算法的行为，也记录实验指标，帮助理解算法选择的取舍。

## 从这里开始

| 文件或目录 | 内容 |
| --- | --- |
| [main.py](main.py) | 应用启动入口 |
| [algorithms.py](algorithms.py) | 五种寻路算法 |
| [experiment.py](experiment.py) | 实验运行与结果导出类 |
| [tests/selfcheck.py](tests/selfcheck.py) | 功能自检脚本 |
| [screenshots/](screenshots/) | 界面预览 |
| [docs/毕业设计论文.md](docs/%E6%AF%95%E4%B8%9A%E8%AE%BE%E8%AE%A1%E8%AE%BA%E6%96%87.md) | 设计与实验说明 |

## 使用方法

安装 Python 后，在根目录运行：

~~~sh
python -m pip install -r requirements.txt
python main.py
~~~

需要检查基础逻辑时运行 python -m tests.selfcheck。experiment.py 提供 ExperimentRunner 类，由应用调用，不是独立实验命令。导出 CSV 会按指定路径写入，已有结果应先备份。

## 当前状态

这是学习与毕业设计项目。计时、探索节点数和路径长度受迷宫、种子、起终点及机器环境影响，我保留具体实验条件，不把单次结果当作普遍排名。

## 参考与许可

许可文件：[LICENSE](LICENSE)。
