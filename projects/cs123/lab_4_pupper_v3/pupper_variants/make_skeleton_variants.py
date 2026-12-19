import xml.etree.ElementTree as ET
import mujoco


def make_model(name, scale, mass_scale):

    tree = ET.parse("skeleton.xml")
    root = tree.getroot()

    # 设置模型名称
    root.set("model", name)

    # 计算变体的腿长
    L1 = 0.08 * scale
    L2 = 0.11 * scale

    # 指定资源目录
    compiler = ET.Element(
        "compiler",
        angle="radian",
        meshdir="../meshes/stl/",
        autolimits="true"
    )

    root.insert(0, compiler)

    # 设置默认物理参数
    default = ET.fromstring(f"""
    <default>

        <joint armature="0.003"
               damping="0.04"
               frictionloss="0.002"
               limited="true"/>

        <geom contype="0" conaffinity="0"/>

        <default class="variant_torso">
            <geom type="box"
                  size="0.10 0.055 0.025"
                  mass="{1.506 * mass_scale}"/>
        </default>

        <default class="variant_ballast">
            <geom type="box"
                  size="0.001 0.001 0.001"
                  mass="0"
                  rgba="0 0 0 0"/>
        </default>

        <default class="variant_hip">
            <geom type="sphere"
                  size="0.026"
                  mass="0.045"/>
        </default>

        <default class="variant_thigh">
            <geom type="capsule"
                  fromto="0 0 0 0 0 {-L1}"
                  size="0.013"
                  mass="{0.186 * scale}"/>
        </default>

        <default class="variant_calf">
            <geom type="capsule"
                  fromto="0 0 0 0 0 {-L2}"
                  size="0.011"
                  mass="{0.05 * scale}"/>
        </default>

        <default class="variant_foot">
            <geom type="sphere"
                  pos="0 0 {-L2}"
                  size="0.018"
                  mass="0.02"
                  contype="1"
                  conaffinity="1"
                  condim="3"
                  friction="1.2 0.04 0.01"/>

            <site pos="0 0 {-L2}" size="0.015"/>
        </default>

    </default>
    """)

    root.insert(1, default)

    # 同步修改四个膝关节的安装位置
    for leg in ["FL", "FR", "RL", "RR"]:

        calf = root.find(f".//body[@name='{leg}_calf']")

        calf.set("pos", f"0 0 {-L1}")

    # 移除尺寸固定的腿部视觉网格
    for body in root.iter("body"):
        for geom in list(body.findall("geom")):
            if geom.get("mesh") in [
                "hip_mesh",
                "upper_leg_mesh",
                "lower_leg_mesh"
            ]:
                body.remove(geom)

    # 保存模型
    filename = name + ".xml"

    ET.indent(tree)
    tree.write(filename, encoding="utf-8")

    # 检查模型能否正常加载
    model = mujoco.MjModel.from_xml_path(filename)

    print(name)
    print("大腿长度：", L1)
    print("小腿长度：", L2)
    print("总质量：", sum(model.body_mass))
    print("模型维度：", model.nq, model.nv, model.nu)
    print("-" * 40)


# 生成三种机器人模型
make_model("skeleton_original", 1.0, 1.0)
make_model("skeleton_long_leg", 1.5, 1.0)
make_model("skeleton_heavy", 1.0, 2.0)