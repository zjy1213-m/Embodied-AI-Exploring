import mujoco
import numpy as np
import matplotlib.pyplot as plt

files = ["robot.xml", "robot_heavy.xml"]

for filename in files:

    model = mujoco.MjModel.from_xml_path(filename)
    data = mujoco.MjData(model)

    home_id = mujoco.mj_name2id(
        model,
        mujoco.mjtObj.mjOBJ_KEY,
        "home"
    )

    mujoco.mj_resetDataKeyframe(model, data, home_id)

    dt = model.opt.timestep
    heights = []
    times = []

    for i in range(round(5 / dt)):

        data.ctrl[:] = np.zeros(12)

        mujoco.mj_step(model, data)

        heights.append(data.qpos[2])
        times.append(data.time)

    std = np.std(heights[-round(1 / dt):]) * 1000

    print(filename)
    print("总质量：", sum(model.body_mass))
    print("最终高度：", heights[-1])
    print("高度标准差：", std)

    plt.plot(times, heights, label=filename)

plt.xlabel("Time (s)")
plt.ylabel("Base height (m)")
plt.legend()
plt.grid()
plt.show()