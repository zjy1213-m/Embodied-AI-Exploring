import mujoco
import numpy as np
import matplotlib.pyplot as plt

model = mujoco.MjModel.from_xml_path("robot.xml")
data = mujoco.MjData(model)
home_id = mujoco.mj_name2id(
    model,
    mujoco.mjtObj.mjOBJ_KEY,
    "home"
)
mujoco.mj_resetDataKeyframe(model, data, home_id)
mujoco.mj_forward(model, data)
STAND_POSE=np.zeros(12)
dt=model.opt.timestep
duration=5;
steps=round(duration/dt)
heights=[]
times=[]
for i in range(steps):
    data.ctrl[:]=STAND_POSE
    mujoco.mj_step(model,data)
    heights.append(data.qpos[2])
    times.append(data.time);

last_second=round(1/dt)
std=np.std(heights[-last_second:])*1000

print("最终机身高度：", heights[-1], "m")
print("最后1秒高度标准差：", std, "mm")
print("接触点数量：", data.ncon)
print("高度是否稳定：", std < 5)
plt.plot(times, heights)

plt.xlabel("Time (s)")
plt.ylabel("Base height (m)")
plt.title("Pupper Standing")

plt.grid()
plt.show()