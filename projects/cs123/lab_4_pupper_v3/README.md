# Lab 4 | 从几何骨架到四足机器人

**学习时间：2026-12-19** · [完整学习记录](../../../notes/2026-12-19_cs123_lab4.md) · [原课程第 4 章](https://datawhalechina.github.io/dive-into-embodied-ai/docs/practices/quadruped/cs123/quadruped-mjcf)

![无 STL 的真实 MuJoCo 站立仿真](portfolio/skeleton_standing.gif)

![三形态高度对比](portfolio/standing_comparison.png)

![控制参数扫描](portfolio/pd_heatmaps.png)

## 文件说明

| 文件 | 用途 |
| --- | --- |
| robot_simple.xml | 本次从后期骨架生成的无 mesh 可运行几何模型（非早期原快照） |
| robot_fixed.xml | 原固定机身模型 |
| robot.xml | 原完整浮动基座模型 |
| robot_heavy.xml | 原完整模型加重版 |
| control_test.py / keyframe_test.py / imu_test.py | 原单关节、初始姿态及 IMU 练习 |
| stand_test.py / make_variant.py / compare_variants.py | 原零位站立及机身加重对照 |
| pupper_variants/ | 原形态骨架、生成脚本、站姿搜索、显式 PD 仿真和增益扫描 |
| reproduce_results.py | 新增无 mesh 复测、数值表、曲线、热力图及真实仿真 GIF |
| verify_models.py | 新增完整 mesh 版本结构、关节索引、关键帧、传感器及站立复测 |
| portfolio/ | 本次实际仿真输出的图像、GIF 和 CSV |

## 运行

在仓库根目录打开 PowerShell：

```powershell
cd projects/cs123/lab_4_pupper_v3
python -m pip install -r ../requirements.txt
python reproduce_results.py
```

上述复测会从既有形态变体中去掉只用于视觉的零密度非碰撞 mesh，保存无 STL 的 robot_simple.xml 和其他形态 XML，运行实测并生成 portfolio。该流程不需要下载第三方网格；GIF 使用 MuJoCo Renderer，如图形环境不支持则显示真实采样的关节和足端坐标。

### 完整 mesh 模型运行（需合法取得第三方网格）

参考 [Datawhale 配套模型 XML](https://github.com/datawhalechina/dive-into-embodied-ai/blob/master/codes/practices/quadruped/cs123/assets/mjcfs/pupper_v3_fixed.xml) 中的文件名，以及原课程说明。获取已获许可的 13 个 STL 后放入本目录的 meshes/stl/；该目录由仓库 .gitignore 排除，不随仓库分发。

```powershell
python verify_models.py
python -m mujoco.viewer --mjcf robot_fixed.xml
python -m mujoco.viewer --mjcf robot.xml
```

原 control_test.py 的目标与打印索引不一致，imu_test.py 未实际重置关键帧与 forward；这些历史练习代码未篡改，用 verify_models.py 补充经过复测的版本。原形态生成脚本需在 pupper_variants 目录运行，并同样需要模型网格；新 reproduce_results.py 不需要。

公开图像为几何模型重新录制，第三方 mesh 完整渲染仅个人查看，需确认展示授权再发布。
