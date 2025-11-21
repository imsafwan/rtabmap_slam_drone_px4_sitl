#!/bin/bash
#
# Run all Gazebo → ROS2 bridges for RGB, depth, IMU
# And publish static TFs for camera

echo "=== Starting SLAM bridge for PX4 Gazebo Drone ==="

###############################################################
# 1) RGB CAMERA (image + camera_info)
###############################################################
ros2 run ros_gz_bridge parameter_bridge \
'/world/my_world/warehouse_my/model/x500_depth_0/link/camera_link/sensor/IMX214/image@sensor_msgs/msg/Image[gz.msgs.Image' \
'/world/my_world/warehouse_my/model/x500_depth_0/link/camera_link/sensor/IMX214/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo' \
--ros-args \
  -r /world/my_world/warehouse_my/model/x500_depth_0/link/camera_link/sensor/IMX214/image:=/camera/image_raw \
  -r /world/my_world/warehouse_my/model/x500_depth_0/link/camera_link/sensor/IMX214/camera_info:=/camera/camera_info &

sleep 1


###############################################################
# 2) IMU
###############################################################
ros2 run ros_gz_bridge parameter_bridge \
'/world/my_world/warehouse_my/model/x500_depth_0/link/base_link/sensor/imu_sensor/imu@sensor_msgs/msg/Imu[gz.msgs.IMU' \
--ros-args \
  -r /world/my_world/warehouse_my/model/x500_depth_0/link/base_link/sensor/imu_sensor/imu:=/imu/data &

sleep 1


###############################################################
# 3) DEPTH IMAGE
###############################################################
ros2 run ros_gz_bridge parameter_bridge \
'/depth_camera@sensor_msgs/msg/Image[gz.msgs.Image' \
--ros-args \
  -r /depth_camera:=/camera/depth/image_raw &

sleep 1


ros2 run ros_gz_bridge parameter_bridge /clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock $

sleep 1

###############################################################
# 4) STATIC TF: base_link → camera_link -> /IMX214
# (YOU MUST UPDATE THESE NUMBERS IF CAMERA IS OFFSET!)
###############################################################
ros2 run tf2_ros static_transform_publisher \
0.12 0.03 0.242 \
-0.7071068 0 0 0.7071068 \
base_link x500_depth_0/camera_link &

sleep 1


ros2 run tf2_ros static_transform_publisher \
0 0 0  0 0 0 \
x500_depth_0/camera_link x500_depth_0/camera_link/IMX214 &

sleep 1


ros2 run tf2_ros static_transform_publisher \
0 0 0 0 0 0 \
base_link x500_depth_0/base_link/sensor/imu_sensor

echo "=== All bridges and TF publishers are running ==="
echo "Press CTRL+C to stop everything."
wait
