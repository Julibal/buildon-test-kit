"""A starting point for ROS 2. Change the topic names to match your robot. Not yet tested on a real robot.

In:  /wrist/wrench (geometry_msgs/WrenchStamped), /gripper/joint_states (sensor_msgs/JointState), /hand/pose (geometry_msgs/PoseStamped)
Out: /gripper/squeeze (std_msgs/Float64, newtons per finger), /hand/rise (std_msgs/Float64, metres a second)
"""
import os, sys
import rclpy
from geometry_msgs.msg import PoseStamped, WrenchStamped
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from buildon_lite import LiteGrip

NEWTONS_PER_EFFORT = 1.0      # measure once for your gripper


class LiteNode(Node):
    def __init__(self):
        super().__init__("buildon_lite")
        self.grip, self.load, self.squeeze, self.height, self.top = LiteGrip(max_squeeze=20, max_weight=0.5), None, None, None, None
        self.create_subscription(WrenchStamped, "/wrist/wrench", lambda m: setattr(self, "load", -m.wrench.force.z), 10)
        self.create_subscription(JointState, "/gripper/joint_states", lambda m: setattr(self, "squeeze", abs(m.effort[0]) * NEWTONS_PER_EFFORT), 10)
        self.create_subscription(PoseStamped, "/hand/pose", lambda m: setattr(self, "height", m.pose.position.z), 10)
        self.out, self.rise = self.create_publisher(Float64, "/gripper/squeeze", 10), self.create_publisher(Float64, "/hand/rise", 10)
        self.create_timer(0.01, self.tick)

    def tick(self):
        if None in (self.load, self.squeeze, self.height):
            return
        c = self.grip.step(self.get_clock().now().nanoseconds / 1e9, self.squeeze, self.load, self.height)
        if c.speed == "go" and self.top is None:
            self.top = self.height + 0.2
        done = self.top is not None and self.height >= self.top
        self.out.publish(Float64(data=float(c.squeeze)))
        self.rise.publish(Float64(data=0.0 if done else {"hold": 0.0, "slow": c.rise, "go": 0.1}[c.speed]))


rclpy.init()
rclpy.spin(LiteNode())
