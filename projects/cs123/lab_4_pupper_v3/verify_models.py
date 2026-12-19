"""对本地完整 mesh 模型复测结构、控制索引、home、IMU 和机身高度。"""
from pathlib import Path
import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parent


def load(name):
    return mujoco.MjModel.from_xml_path(str(ROOT / name))


def reset(model):
    data = mujoco.MjData(model)
    key = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, "home")
    assert key >= 0
    mujoco.mj_resetDataKeyframe(model, data, key)
    mujoco.mj_forward(model, data)
    return data


def stand(model):
    d = reset(model)
    heights=[]
    for _ in range(round(5/model.opt.timestep)):
        d.ctrl[:] = 0
        mujoco.mj_step(model,d)
        heights.append(float(d.qpos[2]))
    return heights[-1],float(np.std(heights[-round(1/model.opt.timestep):])*1000),int(d.ncon)


def main():
    fixed = load("robot_fixed.xml")
    floating = load("robot.xml")
    assert (fixed.nq,fixed.nv,fixed.nu)==(12,12,12)
    assert (floating.nq,floating.nv,floating.nu)==(19,18,12)
    for name,model in [("fixed",fixed),("floating",floating)]:
        print(name, "nq nv nu", model.nq,model.nv,model.nu,"mass",sum(model.body_mass))
    d=reset(fixed)
    a=2
    j=int(fixed.actuator_trnid[a,0])
    qadr=int(fixed.jnt_qposadr[j])
    d.ctrl[a]=.5
    mujoco.mj_forward(fixed,d)
    initial=float(d.actuator_force[a])
    for _ in range(100):
        mujoco.mj_step(fixed,d)
    print("same joint/actuator",fixed.joint(j).name,"target",d.ctrl[a],"initial force",initial,"actual angle",d.qpos[qadr])
    before=float(d.qpos[qadr])
    mujoco.mj_resetDataKeyframe(fixed,d,mujoco.mj_name2id(fixed,mujoco.mjtObj.mjOBJ_KEY,"home"))
    mujoco.mj_forward(fixed,d)
    print("keyframe before/after",before,d.qpos[qadr])
    d=reset(floating)
    for name in ["body_quat","body_gyro","body_acc","global_position","global_linvel","global_angvel"]:
        print(name,d.sensor(name).data.copy())
    for name in ["robot.xml","robot_heavy.xml"]:
        print(name,"final height m / last sec std mm / ncon",stand(load(name)))

if __name__=="__main__":
    main()
