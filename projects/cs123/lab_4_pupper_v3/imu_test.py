import mujoco

model = mujoco.MjModel.from_xml_path("robot.xml")
data = mujoco.MjData(model)

# 恢复初始姿态
home_id = mujoco.mj_name2id(
    model,
    mujoco.mjtObj.mjOBJ_KEY,
    "home"
)
# 读取传感器数据
quat = data.sensor("body_quat").data
gyro = data.sensor("body_gyro").data
acc = data.sensor("body_acc").data
pos = data.sensor("global_position").data
vel = data.sensor("global_linvel").data
angvel = data.sensor("global_angvel").data

print("姿态四元数：", quat)
print("陀螺仪：", gyro)
print("加速度计：", acc)
print("全局位置：", pos)
print("全局线速度：", vel)
print("全局角速度：", angvel)