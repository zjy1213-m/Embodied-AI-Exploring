import mujoco
import numpy as np
import matplotlib.pyplot as plt

from find_stand_pose import find_stand_pose, leg_xz


def simulate_stand(model, pose, kp, kd):

    data = mujoco.MjData(model)

    # 获取12个驱动关节的位置和速度索引
    joint_ids = model.actuator_trnid[:, 0]

    qpos_ids = model.jnt_qposadr[joint_ids]
    qvel_ids = model.jnt_dofadr[joint_ids]

    # 读取腿长
    L1 = np.linalg.norm(model.body("FL_calf").pos)
    L2 = np.linalg.norm(model.site("FL_foot").pos)

    # 计算站立姿势下的足端高度
    _, z = leg_xz(pose[1], pose[2], L1, L2)

    # 设置机身的初始高度和姿态
    data.qpos[2] = -z + 0.018 + 0.012
    data.qpos[3:7] = [1, 0, 0, 0]

    # 设置12个关节的初始角度
    data.qpos[qpos_ids] = pose

    mujoco.mj_forward(model, data)

    dt = model.opt.timestep

    times = []
    heights = []

    # 模拟5秒
    for i in range(round(5 / dt)):

        # 读取实际关节角度及速度
        q = data.qpos[qpos_ids]
        qdot = data.qvel[qvel_ids]

        # 自己计算PD控制力矩
        tau = kp * (pose - q) - kd * qdot

        # 限制力矩大小
        data.ctrl[:] = np.clip(tau, -18, 18)

        # 推进一步物理仿真
        mujoco.mj_step(model, data)

        times.append(data.time)
        heights.append(data.qpos[2])

    # 计算最后一秒的高度标准差
    std = np.std(heights[-round(1 / dt):]) * 1000

    # 检查四只脚是否接触地面
    foot_contacts = set()

    for contact in data.contact:

        names = [
            model.geom(contact.geom1).name,
            model.geom(contact.geom2).name
        ]

        if "floor" in names:
            foot_contacts.update(
                n for n in names if n.endswith("_foot_geom")
            )

    # 计算机身倾斜角度
    quat = data.qpos[3:7]

    tilt = np.degrees(
        np.arccos(
            np.clip(
                1 - 2 * (quat[1]**2 + quat[2]**2),
                -1, 1
            )
        )
    )

    # 判断是否稳定站立
    stable = (
        std < 5
        and len(foot_contacts) == 4
        and tilt < 15
        and heights[-1] > 0.08
    )

    return times, heights, std, len(foot_contacts), tilt, stable


if __name__ == "__main__":

    files = [
        "skeleton_original.xml",
        "skeleton_long_leg.xml",
        "skeleton_heavy.xml"
    ]

    for filename in files:

        model = mujoco.MjModel.from_xml_path(filename)

        pose = find_stand_pose(model)

        times, heights, std, feet, tilt, stable = simulate_stand(
            model, pose, kp=60, kd=1
        )

        print(filename)
        print("最终高度：", heights[-1], "m")
        print("高度标准差：", std, "mm")
        print("接触地面的脚：", feet)
        print("机身倾斜角：", tilt)
        print("是否站稳：", stable)
        print("-" * 40)

        plt.plot(times, heights, label=filename)

    plt.xlabel("Time (s)")
    plt.ylabel("Base height (m)")
    plt.legend()
    plt.grid()
    plt.show()