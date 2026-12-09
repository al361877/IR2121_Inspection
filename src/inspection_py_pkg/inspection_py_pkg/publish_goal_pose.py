import argparse
import json
import os
import sys
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from rclpy.time import Time
import time
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from ament_index_python.packages import get_package_share_directory
import math
class PublisherGoalPoseNode(Node):
    def __init__(self, lang="es"):
        super().__init__("publish_goal_pose")
        self.lang = lang if lang in ["es", "en", "cat"] else "es"
        self.locales = self.load_locales()
        self.initial_pose_pub_ = self.create_publisher(PoseWithCovarianceStamped, "initialpose", 10)
        self.publishers_ = self.create_publisher(PoseStamped, "goal_pose", 10)
        self.subscription_ = self.create_subscription(
            PoseWithCovarianceStamped, "amcl_pose", self.amcl_pose_listener, 10
        )
        # self.publish_initial_pose(x=-17.0, y=-3, z=0.0, w=1.0)
        
        self.array_of_goals = []
        pkg_share = get_package_share_directory('inspection_py_pkg')
        ruta_archivo = os.path.join(pkg_share, 'config', 'config_ubis.txt')
        with open(ruta_archivo, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                if not linea.strip(): 
                    continue
                ubi_array = [val.strip() for val in linea.strip().split(",")]
                self.array_of_goals.append((
                    float(ubi_array[0]),
                    float(ubi_array[1]),
                    float(ubi_array[2]),
                    float(ubi_array[3])
                ))
        self.goal_pose = None       
        self.goal_reached = False
        self.get_logger().info(self.t("node_started"))

        # postion x,y oritnetation z,w
        
        self.finished_goals = False
        self.startup_timer = self.create_timer(1.0, self.try_start_publishing)
        self.bridge = CvBridge()
        self.sub_image_ = self.create_subscription(
            Image, 
            '/camera/image_raw', 
            self.image_callback, 
            10
        )
        self.n_door = 1
        self.latest_image = None
        
    import math


    def quat_to_yaw(self, q) -> float:
        # Válido para rotación en 2D (roll y pitch cercanos a 0)
        siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
        return math.atan2(siny_cosp, cosy_cosp)


    def normalize_angle(self, angle: float) -> float:
        return math.atan2(math.sin(angle), math.cos(angle))

    def publish_initial_pose(self, x,y,z,w):
            msg = PoseWithCovarianceStamped()
            msg.header.frame_id = "map"
            msg.header.stamp = self.get_clock().now().to_msg()
    
            msg.pose.pose.position.x = float(x)
            msg.pose.pose.position.y = float(y)
            msg.pose.pose.orientation.z = float(z)
            msg.pose.pose.orientation.w = float(w)
    
            covariance = [0.0] * 36
            covariance[0] = 0.25   
            covariance[7] = 0.25   
            covariance[35] = 0.068 
            msg.pose.covariance = covariance
    
            self.initial_pose_pub_.publish(msg)
            self.get_logger().info(self.t("initial_pose_sent").format(x=x, y=y))
    

    def try_start_publishing(self):
        if self.publishers_.get_subscription_count() == 0:
            self.get_logger().warn(self.t("no_listeners"))
            return
        self.startup_timer.cancel()
        self.publish_pose()


    def load_locales(self):
        json_path = os.path.join(os.path.dirname(__file__), "locales.json")
        if not os.path.exists(json_path):
            json_path = "locales.json"
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def t(self, key: str) -> str:
        return self.locales.get(self.lang, self.locales["es"]).get(key, key)

    
    
    def publish_pose(self,waiting=False):
        if waiting and self.goal_pose is not None:
            self.goal_pose.header.stamp = self.get_clock().now().to_msg()
            self.publishers_.publish(self.goal_pose)
            return

        if len(self.array_of_goals) == 0:
            return

        x, y, z, w = self.array_of_goals.pop(0)
        self.goal_reached = False

        msg = PoseStamped()
        msg.header.frame_id = "map"
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.pose.position.x = x
        msg.pose.position.y = y
        msg.pose.orientation.w = w
        msg.pose.orientation.z = z

        self.goal_pose = msg
        self.get_logger().info(
            self.t("publishing_goal").format(
                x=msg.pose.position.x, y=msg.pose.position.y
            )
        )
        self.publishers_.publish(msg)

    def amcl_pose_listener(self, msg: PoseWithCovarianceStamped):
        if self.goal_pose is None or self.finished_goals:
            return

        current_pose = msg.pose.pose
        dx = self.goal_pose.pose.position.x - current_pose.position.x
        dy = self.goal_pose.pose.position.y - current_pose.position.y
        dist_sq = (dx**2 + dy**2)

        goal_yaw = self.quat_to_yaw(self.goal_pose.pose.orientation)
        current_yaw = self.quat_to_yaw(current_pose.orientation)
        yaw_error = abs(self.normalize_angle(goal_yaw - current_yaw))

        if dist_sq <= 0.5**2 and yaw_error <= 0.15:
            self.save_photo()
            if len(self.array_of_goals) == 0:
                self.get_logger().info(self.t("all_goals_reached"))
                self.finished_goals = True
                return
            self.get_logger().info(self.t("goal_reached"))
            self.goal_reached = True
            self.publish_pose(waiting=False)
            return

        goal_time = Time.from_msg(self.goal_pose.header.stamp)
        elapsed_time = (self.get_clock().now() - goal_time).nanoseconds / 1e9

        if elapsed_time > 10.0:
            self.get_logger().warn(self.t("timeout_exceeded"))
            self.publish_pose(waiting=True)


    def image_callback(self, msg: Image):
        self.latest_image = msg

    def save_photo(self):
        if self.latest_image is None:
            self.get_logger().warn("No hay fotogramas de la cámara disponibles aún.")
            return

        cv_image = self.bridge.imgmsg_to_cv2(self.latest_image, desired_encoding='bgr8')
        filename = f'foto_waffle_{self.n_door}.jpg'
        cv2.imwrite(filename, cv_image)
        self.get_logger().info(f'¡Foto guardada correctamente como {filename}!')
        self.n_door += 1


def main(args=None):
    parser = argparse.ArgumentParser(description="Publisher Goal Pose Node")
    parser.add_argument(
        "--lang",
        "-l",
        type=str,
        default="es",
        choices=["es", "en", "cat"],
        help="Idioma: es, en, cat",
    )
    parser.add_argument(
        "pos_lang",
        nargs="?",
        default=None,
        choices=["es", "en", "cat"],
        help="Idioma posicional",
    )

    parsed_args, ros_args = parser.parse_known_args()
    selected_lang = (
        parsed_args.pos_lang if parsed_args.pos_lang else parsed_args.lang
    )

    rclpy.init(args=ros_args)
    node = PublisherGoalPoseNode(lang=selected_lang)

    while rclpy.ok() and not node.finished_goals:
        rclpy.spin_once(node, timeout_sec=0.1)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
