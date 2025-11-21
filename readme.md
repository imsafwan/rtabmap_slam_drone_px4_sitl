

# Visual SLAM with Drone (Gazebo + MAVSDK)

<div align="center">
  <img src="src/3d_map.png" alt="GPS Nav" width="500"/>
  <br>
</div> 




### Watch Video:
 

<p align="center">
  <a href="https://youtu.be/eu03NUU_ypk" target="_blank">
    <img src="https://img.youtube.com/vi/eu03NUU_ypk/hqdefault.jpg" 
         alt="YouTube Video" width="480"/>
  </a>
</p>



This repository provides a minimal and functional setup to run visual SLAM with a PX4-controlled drone in Gazebo, using MAVSDK for teleoperation and ROS 2 for SLAM (RTAB-Map).

Contents:
- `teleop.py` — keyboard teleoperation using `mavsdk` offboard velocity commands.
- `traj.py` — helper file for custom trajectories (user defined).
- `slam_bridge.sh` — ROS 2 ↔ Gazebo bridge for image, depth, and IMU streams (user-defined)


## System Overview

This setup integrates the following components:

- PX4 SITL running a depth-camera equipped drone (x500_depth)

- Gazebo (Ignition / Harmonic) physics and rendering

- ros-gz bridge to forward camera + depth + IMU to ROS2

- RTAB-Map performing real-time visual SLAM

- MAVSDK controlling the drone with offboard velocity inputs


## Workflow Summary

A typical run involves:

- Launch PX4 SITL with Gazebo

- Start SLAM bridge (slam_bridge.sh) to publish RGB, depth, camera info, and IMU into ROS 2

- Fly using teleoperation with teleop.py

- Run RTAB-Map to build a live 3D map

Quick Start
-----------
Example commands (high level):

```bash
# 1) Launch PX4 SITL + Gazebo
make px4_sitl gz_x500_depth

# 2) Start SLAM bridges (RGB, depth, IMU → ROS2)
cd ~/slam_ws
./slam_bridge.sh

# 3) Fly the drone using MAVSDK teleop
python3 teleop.py

# 4) Run RTAB-Map RGB-D SLAM
ros2 launch rtabmap_launch rtabmap.launch.py \
    rgbd_odometry:=true \
    subscribe_depth:=true \
    subscribe_rgb:=true \
    approx_sync:=true \
    rgb_topic:=/camera/image_raw \
    depth_topic:=/camera/depth/image_raw \
    camera_info_topic:=/camera/camera_info \
    imu_topic:=/imu/data \
    frame_id:=base_link \
    rtabmap_args:="--delete_db_on_start"
```

