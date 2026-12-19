"""Lab 4 复测及可公开的无 STL 仿真可视化。Windows / MuJoCo 4.1.0."""
from pathlib import Path
import csv
import sys
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mujoco
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
VAR = ROOT / "pupper_variants"
OUT = ROOT / "portfolio"
sys.path.insert(0, str(VAR))
from find_stand_pose import find_stand_pose, leg_xz
from simulate_stand import simulate_stand

NAMES = ["original", "long_leg", "heavy"]
KP = [10, 30, 60, 120]
KD = [0.5, 1, 2, 5]


def geometry_only(path):
    """只去掉零密度、非碰撞的视觉网格，保留质量、关节、碰撞与控制。"""
    tree = ET.parse(path)
    root = tree.getroot()
    for asset in root.findall("asset"):
        for mesh in list(asset.findall("mesh")):
            asset.remove(mesh)
    for body in root.iter():
        for geom in list(body.findall("geom")):
            if geom.get("type") == "mesh":
                if geom.get("density") != "0" or geom.get("contype") != "0" or geom.get("conaffinity") != "0":
                    raise ValueError("不可自动移除参与物理计算的网格")
                body.remove(geom)
    compiler = root.find("compiler")
    if compiler is not None:
        compiler.attrib.pop("meshdir", None)
    ET.indent(tree)
    dest = ROOT / ("robot_simple.xml" if path.stem == "skeleton_original" else f"{path.stem}_geom.xml")
    tree.write(dest, encoding="utf-8", xml_declaration=True)
    return dest


def motion_frames(model, pose, seconds=5, fps=12):
    """和原 simulate_stand.py 相同的初始化及 PD 力矩；每帧保存物理状态。"""
    d = mujoco.MjData(model)
    ids = model.actuator_trnid[:, 0]
    qi, vi = model.jnt_qposadr[ids], model.jnt_dofadr[ids]
    L1 = np.linalg.norm(model.body("FL_calf").pos)
    L2 = np.linalg.norm(model.site("FL_foot").pos)
    _, z = leg_xz(pose[1], pose[2], L1, L2)
    d.qpos[2] = -z + .03
    d.qpos[3:7] = [1, 0, 0, 0]
    d.qpos[qi] = pose
    mujoco.mj_forward(model, d)
    camera = mujoco.MjvCamera()
    camera.lookat[:] = [0, 0, .13]
    camera.distance, camera.azimuth, camera.elevation = .76, 130, -22
    imgs = []
    poses = []
    def sample():
        pts = []
        for leg in ["FL","FR","RL","RR"]:
            pts.append(np.vstack([d.xpos[model.body(leg+"_hip").id], d.xpos[model.body(leg+"_calf").id], d.site_xpos[model.site(leg+"_foot").id]]))
        poses.append((d.time, d.xpos[model.body("base").id].copy(), np.array(pts)))
        if renderer:
            renderer.update_scene(d, camera=camera)
            imgs.append(Image.fromarray(renderer.render().copy()))
    renderer = None
    try:
        renderer = mujoco.Renderer(model, height=360, width=480)
    except Exception as exc:
        print("Offscreen renderer unavailable; using measured body/site coordinates:", exc)
    next_t = 0
    try:
        for _ in range(round(seconds/model.opt.timestep)):
            if d.time + .5*model.opt.timestep >= next_t:
                sample()
                next_t += 1/fps
            d.ctrl[:] = np.clip(60*(pose-d.qpos[qi])-d.qvel[vi], -18, 18)
            mujoco.mj_step(model, d)
    finally:
        if renderer:
            renderer.close()
    if imgs:
        return imgs
    # Fallback still shows real sampled simulation state, never a guessed animation.
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    for t, base, legs in poses:
        fig = plt.Figure(figsize=(4.8,3.6), dpi=100)
        canvas = FigureCanvasAgg(fig)
        ax = fig.add_subplot(projection="3d")
        ax.set(xlim=(-.27,.27), ylim=(-.24,.24), zlim=(0,.32), xlabel="x (m)", ylabel="y (m)", zlabel="z (m)", title=f"MuJoCo site coordinates | t={t:.2f}s")
        ax.scatter(*base, color="#334155", s=100)
        for leg, color in zip(legs, ["#0f766e","#2563eb","#ea580c","#9333ea"]):
            ax.plot(*leg.T, "-o", lw=3, color=color)
        ax.view_init(23, 120)
        canvas.draw()
        imgs.append(Image.fromarray(np.asarray(canvas.buffer_rgba())[...,:3].copy()))
    return imgs


def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    fig, ax = plt.subplots(figsize=(8,4.5))
    fig2, grid = plt.subplots(1, 3, figsize=(12,4), layout="constrained")
    from matplotlib.colors import LogNorm
    cmap = plt.get_cmap("viridis").copy()
    cmap.set_bad("#e5e7eb")
    norm = LogNorm(vmin=1e-6, vmax=5)
    for name, panel in zip(NAMES, grid):
        path = geometry_only(VAR / f"skeleton_{name}.xml")
        m = mujoco.MjModel.from_xml_path(str(path))
        pose = find_stand_pose(m)
        t,h,std,feet,tilt,stable = simulate_stand(m,pose,60,1)
        ax.plot(t,h,label=name)
        row = dict(model=name,mass_kg=sum(m.body_mass),hfe_rad=pose[1],kfe_rad=pose[2],final_height_m=h[-1],height_std_mm=std,feet=feet,tilt_deg=tilt,stable=stable)
        scores = np.full((len(KD),len(KP)),np.nan)
        for i,kd in enumerate(KD):
            for j,kp in enumerate(KP):
                _,_,s,f,a,ok = simulate_stand(m,pose,kp,kd)
                if ok:
                    scores[i,j]=max(float(s),1e-12)
        i,j=np.unravel_index(np.nanargmin(scores),scores.shape)
        row.update(stable_grid=int(np.isfinite(scores).sum()),best_kp=KP[j],best_kd=KD[i],best_std_mm=scores[i,j])
        rows.append(row)
        image=panel.imshow(scores,origin="lower",cmap=cmap,norm=norm)
        panel.set(xticks=range(4),xticklabels=KP,yticks=range(4),yticklabels=KD,xlabel="Kp",ylabel="Kd",title=name)
        for i in range(4):
            for j in range(4):
                s=scores[i,j]
                panel.text(j,i,"X" if np.isnan(s) else f"{s:.1e}",ha="center",va="center",fontsize=8,color="black" if np.isnan(s) or norm(s)>.5 else "white")
    ax.set(xlabel="Time (s)",ylabel="Base height (m)",title="Lab 4 | Standing response (Kp=60, Kd=1)")
    ax.grid(alpha=.25); ax.legend(); fig.tight_layout()
    fig.savefig(OUT/"standing_comparison.png",dpi=160)
    fig2.colorbar(image,ax=grid.tolist(),label="Final 1 s height std (mm)")
    fig2.savefig(OUT/"pd_heatmaps.png",dpi=170)
    with (OUT/"standing_metrics.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader();writer.writerows(rows)
    for r in rows: print(r)
    m=mujoco.MjModel.from_xml_path(str(ROOT/"robot_simple.xml"))
    frames=motion_frames(m,find_stand_pose(m))
    frames[-1].save(OUT/"skeleton_standing.png")
    frames[0].save(OUT/"skeleton_standing.gif",save_all=True,append_images=frames[1:],duration=83,loop=0,optimize=True)
    print("GIF frames:",len(frames))

if __name__=="__main__":
    main()
