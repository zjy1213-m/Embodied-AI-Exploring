import mujoco
import numpy as np
import matplotlib.pyplot as plt

from matplotlib.colors import LogNorm
from find_stand_pose import find_stand_pose
from simulate_stand import simulate_stand


# 定义需要搜索的参数
kp_grid = [10, 30, 60, 120]
kd_grid = [0.5, 1, 2, 5]

# 三种机器人模型
names = ["original", "long_leg", "heavy"]

# 创建三张热力图
fig, axes = plt.subplots(
    1, 3, figsize=(14, 5), layout="constrained"
)

cmap = plt.get_cmap("viridis").copy()
cmap.set_bad("lightgray")

norm = LogNorm(vmin=1e-6, vmax=5)


for ax, name in zip(axes, names):

    # 加载模型
    model = mujoco.MjModel.from_xml_path(
        f"skeleton_{name}.xml"
    )

    # 搜索站姿
    pose = find_stand_pose(model)

    # 创建4行4列的结果矩阵
    scores = np.full(
        (len(kd_grid), len(kp_grid)),
        np.nan
    )

    # 搜索所有PD参数组合
    for i, kd in enumerate(kd_grid):

        for j, kp in enumerate(kp_grid):

            times, heights, std, feet, tilt, stable = (
                simulate_stand(model, pose, kp, kd)
            )

            # 只记录能够稳定站立的结果
            if stable:
                scores[i, j] = std

    # 找到高度波动最小的稳定方案
    if np.isfinite(scores).any():

        i, j = np.unravel_index(
            np.nanargmin(scores),
            scores.shape
        )

        print(name)
        print("最佳Kp：", kp_grid[j])
        print("最佳Kd：", kd_grid[i])
        print("最小高度标准差：", scores[i, j])
        print("-" * 40)

    # 绘制热力图
    im = ax.imshow(
        scores,
        cmap=cmap,
        norm=norm,
        origin="lower"
    )

    ax.set_xticks(range(len(kp_grid)), kp_grid)
    ax.set_yticks(range(len(kd_grid)), kd_grid)

    ax.set_xlabel("Kp")
    ax.set_ylabel("Kd")
    ax.set_title(name)

    # 每个格子显示实验结果
    for i in range(len(kd_grid)):

        for j in range(len(kp_grid)):

            value = scores[i, j]

            if np.isnan(value):

                label = "X"
                color = "black"

            else:

                label = f"{value:.1e}"
                color = "white" if norm(value) < 0.5 else "black"

            ax.text(
                j, i, label,
                ha="center",
                va="center",
                color=color,
                fontsize=8
            )


# 添加颜色标尺
fig.colorbar(im, ax=axes.tolist(), label="Height std (mm)")

# 保存实验图片
plt.savefig("pd_heatmaps.png", dpi=200)

plt.show()