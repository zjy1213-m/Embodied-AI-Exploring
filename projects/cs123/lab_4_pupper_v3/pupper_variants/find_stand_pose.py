import mujoco
import numpy as np


# 单腿正运动学函数
def leg_xz(hfe, kfe, L1, L2):

    x = -L1 * np.sin(hfe) - L2 * np.sin(hfe + kfe)

    z = -L1 * np.cos(hfe) - L2 * np.cos(hfe + kfe)

    return x, z


# 搜索站立姿态
def find_stand_pose(model):

    # 从实际模型中读取腿长
    L1 = np.linalg.norm(model.body("FL_calf").pos)
    L2 = np.linalg.norm(model.site("FL_foot").pos)

    # 设置目标足端高度
    target_z = -0.14 * L1 / 0.08

    # 生成候选关节角度
    hfe_grid = np.linspace(0.18, 1.20, 220)
    kfe_grid = np.linspace(-2.30, -0.25, 260)

    best_score = float("inf")
    best = None

    # 遍历所有候选组合
    for hfe in hfe_grid:

        for kfe in kfe_grid:

            x, z = leg_xz(hfe, kfe, L1, L2)

            score = (
                (z - target_z) ** 2
                + 0.25 * x ** 2
                + 0.002 * (hfe - 0.7) ** 2
            )

            if score < best_score:

                best_score = score
                best = (hfe, kfe)

    # 将单腿姿态复制给四条腿
    stand_pose = np.tile(
        [0.0, best[0], best[1]],
        4
    )

    return stand_pose


# 分别搜索三个模型的站姿
if __name__ == "__main__":

    files = [
        "skeleton_original.xml",
        "skeleton_long_leg.xml",
        "skeleton_heavy.xml"
    ]

    for filename in files:

        model = mujoco.MjModel.from_xml_path(filename)

        pose = find_stand_pose(model)

        print(filename)
        print("单腿站姿：", pose[:3])
        print("完整站姿：", pose)
        print("-" * 40)