#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from builtin_interfaces.msg import Duration

from control_msgs.action import FollowJointTrajectory, GripperCommand
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

from gazebo_ros_link_attacher.srv import Attach


class PickOnly(Node):

    HOME     = [0.0, -1.05, 0.35, 0.70]
    PRE_PICK = [0.0,  0.45, 0.12, -0.55]
    PICK     = [0.0,  0.62, 0.26, -0.90]
    LIFT     = [0.0,  0.30, 0.45, -0.50]

    OPEN  =  0.010
    CLOSE = -0.010

    def __init__(self):
        super().__init__('pick_only')

        # Arm controller
        self._arm = ActionClient(
            self,
            FollowJointTrajectory,
            '/arm_controller/follow_joint_trajectory'
        )

        # Gripper controller
        self._grip = ActionClient(
            self,
            GripperCommand,
            '/gripper_controller/gripper_cmd'
        )

        # Attach service
        self.attach_client = self.create_client(Attach, '/attach')

        self.get_logger().info("🚀 Pick Node Ready")

    # ─────────────────────────────
    def move_arm(self, positions, secs=3):

        goal = FollowJointTrajectory.Goal()

        traj = JointTrajectory()
        traj.joint_names = ['joint1', 'joint2', 'joint3', 'joint4']

        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = Duration(sec=secs)

        traj.points = [point]
        goal.trajectory = traj

        self._arm.wait_for_server()

        future = self._arm.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)

        result = future.result().get_result_async()
        rclpy.spin_until_future_complete(self, result)

    # ─────────────────────────────
    def move_gripper(self, position):

        goal = GripperCommand.Goal()
        goal.command.position = position
        goal.command.max_effort = 20.0

        self._grip.wait_for_server()

        future = self._grip.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)

        result = future.result().get_result_async()
        rclpy.spin_until_future_complete(self, result)

    # ─────────────────────────────
    def attach_object(self):

        self.get_logger().info("🔧 Attaching object...")

        self.attach_client.wait_for_service()

        req = Attach.Request()

        # ✅ CORRECT NAMES (VERY IMPORTANT)
        req.model_name_1 = "turtlebot3_manipulation_system"
        req.link_name_1  = "gripper_left_link"

        req.model_name_2 = "pick_object2"
        req.link_name_2  = "link"

        future = self.attach_client.call_async(req)
        rclpy.spin_until_future_complete(self, future)

        if future.result().ok:
            self.get_logger().info("✅ OBJECT ATTACHED SUCCESSFULLY")
        else:
            self.get_logger().error("❌ ATTACH FAILED")

    # ─────────────────────────────
    def run(self):

        self.get_logger().info("===== START PICK =====")

        # Move to home
        self.move_arm(self.HOME)
        self.move_gripper(self.OPEN)

        # Approach object
        self.move_arm(self.PRE_PICK)

        # Move down
        self.move_arm(self.PICK)

        # Close gripper
        self.move_gripper(self.CLOSE)

        # Small delay (IMPORTANT → stability)
        import time
        time.sleep(0.5)

        # Attach
        self.attach_object()

        # Lift object
        self.move_arm(self.LIFT)

        self.get_logger().info("✅ PICK COMPLETE")


def main():
    rclpy.init()
    node = PickOnly()
    node.run()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == '__main__':
    main()