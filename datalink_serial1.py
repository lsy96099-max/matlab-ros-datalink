#!/usr/bin/env python3
# coding=utf-8

import rospy

from geometry_msgs.msg import PoseStamped
from geometry_msgs.msg import InertiaStamped
from nav_msgs.msg import Odometry

# ================= UAV =================
class UAV:

    def __init__(self, uav_id):

        self.id = uav_id

        # 初始坐标
        self.init_x = 0.0
        self.init_y = 0.0
        self.init_z = 0.0

        self.init_ok = False

        # 当前坐标
        self.pos_x = 0.0
        self.pos_y = 0.0
        self.pos_z = 0.0

        # mission publisher
        self.mission_pub = rospy.Publisher(
            f"/fcu_bridge/mission_{uav_id:03d}",
            InertiaStamped,
            queue_size=10
        )

        # MATLAB 轨迹
        rospy.Subscriber(
            f"/uav{uav_id}/cmd_pose",
            PoseStamped,
            self.cmd_callback
        )

        # odom
        rospy.Subscriber(
            f"/odom_global_{uav_id:03d}",
            Odometry,
            self.odom_callback
        )

        print(f"[UAV{uav_id}] init ok")

    # ================= ODOM =================
    def odom_callback(self, msg):

        self.pos_x = msg.pose.pose.position.x
        self.pos_y = msg.pose.pose.position.y
        self.pos_z = msg.pose.pose.position.z

        # 记录初始点
        if not self.init_ok:

            self.init_x = self.pos_x
            self.init_y = self.pos_y
            self.init_z = self.pos_z

            self.init_ok = True

            print(f"[UAV{self.id}] 初始坐标:")
            print(self.init_x, self.init_y, self.init_z)

    # ================= MATLAB =================
    def cmd_callback(self, msg):

        if not self.init_ok:
            print(f"[UAV{self.id}] 等待定位...")
            return

        dx = msg.pose.position.x
        dy = msg.pose.position.y
        dz = msg.pose.position.z

        # 相对坐标 -> 全局坐标
        px = self.init_x + dx
        py = self.init_y + dy
        pz = self.init_z + dz

        print(f"\n[UAV{self.id}] MATLAB相对坐标:")
        print(dx, dy, dz)

        print(f"[UAV{self.id}] 转换后目标:")
        print(px, py, pz)

        # ================= mission =================
        mission = InertiaStamped()

        # position
        mission.inertia.com.x = px
        mission.inertia.com.y = py
        mission.inertia.com.z = -pz

        # velocity
        mission.inertia.ixx = 0
        mission.inertia.ixy = 0
        mission.inertia.ixz = 0

        # accel
        mission.inertia.iyy = 0
        mission.inertia.iyz = 0
        mission.inertia.izz = 0

        # yaw
        mission.inertia.m = 0

        self.mission_pub.publish(mission)

        print(f"[UAV{self.id}] mission已发布")

# ================= MAIN =================
class MultiUAV:

    def __init__(self):

        rospy.init_node("multi_uav_datalink")

        self.uavs = []

        for i in range(1,5):
            self.uavs.append(UAV(i))

        print("\n========================")
        print("Multi UAV Datalink Start")
        print("========================")

    def spin(self):
        rospy.spin()

# ================= MAIN =================
if __name__ == "__main__":

    node = MultiUAV()

    node.spin()
