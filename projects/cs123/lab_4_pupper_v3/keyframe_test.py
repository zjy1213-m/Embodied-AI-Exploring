import mujoco
import mujoco.viewer

model = mujoco.MjModel.from_xml_path("robot.xml")
data = mujoco.MjData(model)

data.ctrl[0]=0.5
for i in range(1000):
    mujoco.mj_step(model,data)

print("before:",data.qpos[0])

home_id=mujoco.mj_name2id(
    model,
    mujoco.mjtObj.mjOBJ_KEY,
    "home"
)
mujoco.mj_resetDataKeyframe(model,data,home_id)
mujoco.mj_forward(model,data)
print("after:",data.qpos[0])
mujoco.viewer.launch(model,data)