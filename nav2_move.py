#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from geometry_msgs.msg import PoseWithCovarianceStamped
from nav2_msgs.action import NavigateToPose

import math
import time


def yaw_to_quaternion(yaw):
    return math.sin(yaw/2.0), math.cos(yaw/2.0)


class Nav2Controller(Node):

    def __init__(self):
        super().__init__('nav2_controller')

        self.init_pose_pub = self.create_publisher(
            PoseWithCovarianceStamped,
            '/initialpose',
            10
        )

        self.nav_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')

        self.get_logger().info("Nav2 Controller Ready")

    # ─────────────────────────────────────────────
    # STEP 1: 2D POSE ESTIMATE (MATCHES SPAWN)
    # ─────────────────────────────────────────────
    def set_initial_pose(self, x, y, yaw):

        self.get_logger().info(f"[INIT] x={x}, y={y}, yaw={yaw}")

        msg = PoseWithCovarianceStamped()
        msg.header.frame_id = 'map'
        msg.header.stamp = self.get_clock().now().to_msg()

        msg.pose.pose.position.x = x
        msg.pose.pose.position.y = y
        msg.pose.pose.position.z = 0.0

        qz, qw = yaw_to_quaternion(yaw)
        msg.pose.pose.orientation.z = qz
        msg.pose.pose.orientation.w = qw

        # covariance (same as RViz default)
        msg.pose.covariance[0] = 0.25
        msg.pose.covariance[7] = 0.25
        msg.pose.covariance[35] = 0.068

        # publish multiple times (critical)
        for _ in range(10):
            self.init_pose_pub.publish(msg)
            time.sleep(0.1)

        self.get_logger().info("✅ Initial pose set")

    # ─────────────────────────────────────────────
    # STEP 2: NAV2 GOAL
    # ─────────────────────────────────────────────
    def send_goal(self, x, y, yaw):

        self.get_logger().info(f"[NAV] Goal → x={x}, y={y}, yaw={yaw}")

        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = 'map'
        goal.pose.header.stamp = self.get_clock().now().to_msg()

        goal.pose.pose.position.x = x
        goal.pose.pose.position.y = y

        qz, qw = yaw_to_quaternion(yaw)
        goal.pose.pose.orientation.z = qz
        goal.pose.pose.orientation.w = qw

        self.nav_client.wait_for_server()

        send_future = self.nav_client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_future)

        goal_handle = send_future.result()

        if not goal_handle.accepted:
            self.get_logger().error("❌ Goal rejected")
            return False

        self.get_logger().info("✅ Goal accepted")

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

        self.get_logger().info("🏁 Navigation finished")
        return True


def main():
    rclpy.init()
    node = Nav2Controller()

    # ─────────────────────────────────────────────
    # 🔥 YOUR ACTUAL SPAWN POSE (FIXED)
    init_x = 0.3476
    init_y = -1.2124
    init_yaw = 2.84
    # ─────────────────────────────────────────────

    # 🎯 PICK POSITION (same as your pipeline logic)
    goal_x = 0.8344
    goal_y = 5.7917
    goal_yaw = -0.60  # face -X

    # STEP 1 → 2D pose estimate
    node.set_initial_pose(init_x, init_y, init_yaw)

    time.sleep(2)

    # STEP 2 → navigate
    success = node.send_goal(goal_x, goal_y, goal_yaw)

    if success:
        node.get_logger().info("🔥 Ready → plug your arm pipeline here")

    rclpy.shutdown()


if __name__ == '__main__':
    main()
