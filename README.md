# Embodied AI Learning Journey | 具身智能学习记录

从机器人控制与运动学出发，通过理论学习、代码复现和物理仿真，逐步探索具身智能系统的实现。

这个仓库记录我的学习过程，不只是保存代码，更希望弄清楚每一个算法为什么有效、它在机器人系统中处于什么位置，以及如何验证实验结果。

## 阶段性学习收获

通过 Lab 1–3 的理论学习和仿真实践，我逐步建立了对机器人底层运动控制的整体认识。

- **物理仿真：** 理解 MuJoCo 中机器人模型、关节、执行器及仿真循环之间的关系。
- **反馈控制：** 理解 PD 控制如何根据位置误差与速度误差产生力矩，以及控制参数对动态响应的影响。
- **正运动学：** 掌握坐标系变换和齐次变换矩阵的基本使用，通过关节角计算机器人足端位置。
- **逆运动学：** 理解雅可比矩阵与阻尼最小二乘法的作用，学习从足端目标位置求解关节角。
- **轨迹规划：** 初步理解支撑相、摆动相及周期性足端轨迹的设计思路。
- **工程实践：** 将数学模型转化为 Python 代码，通过 MuJoCo 仿真、数值测试和可视化分析验证算法。

这一阶段的核心收获是理解了机器人从运动目标到实际动作的基本实现链路，为后续四足机器人建模、步态控制和强化学习打下基础。

## 学习路线

目前以 Datawhale 的 [《动手学具身智能》](https://datawhalechina.github.io/dive-into-embodied-ai/) 为主要学习资源，首先完成其中的 [从零到一搭建四足机器人（CS123）](https://datawhalechina.github.io/dive-into-embodied-ai/docs/practices/quadruped/cs123/intro) 实践。

| 日期 | 课程章节 | 实践内容 | 记录 |
| --- | --- | --- | --- |
| 2026-12-01 | 01 执行器与 PD 控制 | Pupper 单关节追踪与频率响应 | [Lab 1](projects/cs123/lab_1_pid_bode/) |
| 2026-12-05 | 02 正运动学 | 单腿 FK、遥操作与工作空间 | [Lab 2](projects/cs123/lab_2_fk_teleop/) |
| 2026-12-05 | 03 逆运动学 | DLS IK 与单腿悬空踏步 | [Lab 3](projects/cs123/lab_3_stepping/) |
| 2026-12-19 | 04 搭建四足机器人 | 从几何骨架到 mesh、站立及形态变体 | [Lab 4](projects/cs123/lab_4_pupper_v3/) |

**第一篇学习记录：** [Learning Log 01 — 从关节控制到单腿踏步](notes/2026-12-01_to_12-05_cs123.md)

**第二篇学习记录：** [Learning Log 02 — 从几何骨架到四足机器人](notes/2026-12-19_cs123_lab4.md)

## 阶段成果

| PD 正弦追踪 | FK 单腿遥操作 | IK 足端轨迹 |
| --- | --- | --- |
| ![HFE tracking](projects/cs123/lab_1_pid_bode/portfolio/hfe_sine_0p3hz.gif) | ![FK teleop](projects/cs123/lab_2_fk_teleop/portfolio/leg_teleop.gif) | ![Stepping](projects/cs123/lab_3_stepping/portfolio/leg_stepping.gif) |

**Lab 4：几何模型站立实验（重新录制）**

![Lab 4 standing](projects/cs123/lab_4_pupper_v3/portfolio/skeleton_standing.gif)

新增学习收获：完成固定/浮动基座建模、12 路执行器配置、关键帧与 IMU、站姿搜索和 PD 参数扫描；认识到机器人外观与物理属性是不同层次的建模问题。

## 下一阶段

- [x] 执行器与 PD 控制
- [x] 正运动学
- [x] 逆运动学
- [x] 四足机器人本体建模
- [ ] 模型驱动步态
- [ ] 强化学习策略训练
- [ ] 语言控制
- [ ] 视觉感知

## 本地运行

本阶段在 Windows / PyCharm 与 Python 3.12.8 环境中进行了数值测试。依赖版本和运行步骤见 [CS123 实验说明](projects/cs123/README.md)。

## 致谢与来源

本仓库是个人学习复现记录，不是课程的原创实现。实验框架及共享模型来源于 Datawhale 的 [dive-into-embodied-ai](https://github.com/datawhalechina/dive-into-embodied-ai)，课程参考 [Stanford CS123](https://cs123-stanford.readthedocs.io/)。

上游仓库声明采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)；保留原作者署名和相同许可条件。第三方模型及资产的具体许可需另行核实，详见 [来源与许可](ATTRIBUTION.md)。


