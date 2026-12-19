# CS123 | 四足机器人基础实验

本目录包含三个实验的本地复现代码、MJCF 场景、共享模块、测试和已有图像结果。

```text
cs123/
├── lab_1_pid_bode/
├── lab_2_fk_teleop/
├── lab_3_stepping/
├── shared/
│   ├── controllers/
│   ├── kinematics/
│   ├── models/
│   │   └── meshes/
│   ├── trajectories/
│   └── viz/
└── requirements.txt
```

三个实验均保留原代码文件名，因为它们依赖共享模块和相对路径。原课程任务说明请通过各实验目录中的参考课程链接查看。

## 环境准备（Windows PowerShell）

进入本目录（从仓库根目录执行）：

```powershell
cd projects/cs123
python -m pip install -r requirements.txt
```

建议使用 PyCharm 中 Python 3.12.8 的既有虚拟环境，或创建独立环境。requirements.txt 记录本次测试使用的核心依赖版本。

## 运行及验证

```powershell
python lab_1_pid_bode/tests.py
python lab_2_fk_teleop/tests.py
python lab_3_stepping/tests.py
```

本地重测日期 2026-12-19，三组测试均返回 exit code 0。Lab 1 检查固定位置误差和低/高频幅值；Lab 2 检查正确轴、错误轴反例及采样点云；Lab 3 检查逆解误差、奇异点反例、轨迹周期闭合及固定基座。

### 交互和图像生成（可选）

```powershell
python lab_2_fk_teleop/starter.py --viewer
python lab_1_pid_bode/make_artifacts.py
python lab_2_fk_teleop/make_artifacts.py
python lab_3_stepping/make_artifacts.py
```

渲染需要正常的图形环境；此次只重新验证了数值测试，没有重新运行 GUI 或 GIF 录制。

## 文件职责

| 文件 | 用途 |
| --- | --- |
| starter.py | 实验算法、仿真循环与可视化入口 |
| tests.py | 数值断言和反例验证 |
| make_artifacts.py | 生成 PNG / GIF |
| models/scene.xml | 实验场景与约束 |
| portfolio/ | 已存在的实验图与 GIF |
| shared/controllers/pd_controller.py | 控制参数、目标与追踪数据 |
| shared/kinematics/ | 齐次变换、运动学和 DLS 工具 |
| shared/trajectories/ | 支撑相与摆动相的周期划分 |
| shared/models/ | 共享机器人单腿 MJCF 和网格依赖 |
| shared/viz/ | 图形及动画工具 |

## 实验边界

单腿复现不等同于完整四足机器人行走或真机测试。Lab 3 目前的 IK 计算会改写动力学使用的 qpos，需后续解耦之后再评价真实物理跟踪。详见[学习记录](../../notes/2026-12-01_to_12-05_cs123.md)。

## 模型资源说明

出于对原作者知识产权的尊重，本仓库不直接分发第三方 STL 网格文件。

实验所需模型请参考 Datawhale 原课程及其配套代码：

https://github.com/datawhalechina/dive-into-embodied-ai

获取相应模型后，将文件放入 shared/models/meshes/ 目录即可恢复实验所需的模型依赖。


## Lab 4：搭建四足机器人（2026-12-19）

[实验代码与运行说明](lab_4_pupper_v3/) · [第二篇学习记录](../../notes/2026-12-19_cs123_lab4.md)

Lab 4 的无 STL 复测入口是 lab_4_pupper_v3/reproduce_results.py。完整 mesh 实验另需本地准备相应网格资源。
