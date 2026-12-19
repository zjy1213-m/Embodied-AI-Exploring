import mujoco
import mujoco.viewer
model=mujoco.MjModel.from_xml_path("robot.xml")
data=mujoco.MjData(model)

data.ctrl[2]=0.5
mujoco.mj_forward(model,data)
print("目标角度：",data.ctrl[0])
print("初始力矩：",data.actuator_force[0])

for i in range(100):
    mujoco.mj_step(model,data)

print("实际角度：",data.qpos[0])

mujoco.viewer.launch(model,data)