#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped


class PublisherGoalPoseNode(Node):
    def __init__(self):
        super().__init__("publish_goal_pose")
        self.publishers_ = self.create_publisher(PoseStamped, "goal_pose", 10)
        self.subscription_ = self.create_subscription(
            PoseWithCovarianceStamped, "amcl_pose", self.amcl_pose_listener, 10
        )
        self.goal_pose = None
        self.goal_reached = False
        self.get_logger().info("Nodo iniciado.")

    def ask_and_publish_pose(self):
        coordenadas = input("Introduce las coordenadas x,y (Ej: 3.1,2.1): ")
        x, y = coordenadas.split(",")
        
        msg = PoseStamped()
        msg.header.frame_id = "map"
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.pose.position.x = float(x.strip())
        msg.pose.position.y = float(y.strip())
        msg.pose.orientation.w = 1.0

        self.goal_pose = msg.pose
        self.get_logger().info(f"Publicando objetivo -> X: {msg.pose.position.x}, Y: {msg.pose.position.y}")
        self.publishers_.publish(msg)

    def amcl_pose_listener(self, msg: PoseWithCovarianceStamped):
        if self.goal_pose is None:
            return

        current_pose = msg.pose.pose  
        dx = self.goal_pose.position.x - current_pose.position.x
        dy = self.goal_pose.position.y - current_pose.position.y

        if (dx**2 + dy**2) <= 0.04:
            self.get_logger().info("Objetivo alcanzado. Cerrando nodo...")
            self.goal_reached = True


def main(args=None):
    rclpy.init(args=args)
    node = PublisherGoalPoseNode()

    node.ask_and_publish_pose()

    while rclpy.ok() and not node.goal_reached:
        rclpy.spin_once(node, timeout_sec=0.1)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()