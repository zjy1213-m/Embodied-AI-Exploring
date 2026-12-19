import xml.etree.ElementTree as ET
tree = ET.parse("robot.xml")
root = tree.getroot()
base=root.find("worldbody/body")
inertial=base.find("inertial")

mass=float(inertial.get("mass"))
inertial.set("mass",str(mass*2))

# 假设质量分布不变，转动惯量也乘以2
inertia = inertial.get("diaginertia").split()

new_inertia = [str(float(x) * 2) for x in inertia]

inertial.set("diaginertia", " ".join(new_inertia))

tree.write("robot_heavy.xml", encoding="utf-8")

print("原始机身质量：", mass)
print("加重机身质量：", mass * 2)