source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1
export TURTLEBOT3_MODEL=waffle_pi
ros2 topic pub --once /goal_pose \
  geometry_msgs/msg/PoseStamped \
  "{header: {stamp: {}, frame_id: 'map'}, \
    pose: {position: {x: 3, y: 3, z: 0.0}, \
           orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}} }"