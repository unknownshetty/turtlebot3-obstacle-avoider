# TurtleBot3 Obstacle Avoider (ROS 2 Jazzy)

An autonomous obstacle-avoiding robot. A Python ROS 2 node reads LiDAR data from a simulated TurtleBot3 in Gazebo and drives it around obstacles without human control.

## Demo

[▶ Watch the demo video](demo.mp4)

## Features

- Reactive obstacle avoidance from 360° LiDAR (`/scan`)
- Turn hysteresis: starts turning below 0.5 m, stops only above 0.8 m, and commits to one direction, which prevents jitter against walls
- Tunable parameters through a YAML file, a launch argument, or live with `ros2 param set`
- One-command launch of Gazebo plus the avoider node
- Ready-made RViz2 layout to visualize the LiDAR scan

## How it works

```mermaid
flowchart LR
    G[Gazebo: TurtleBot3] -- "/scan (LaserScan)" --> N[obstacle_avoider node]
    N -- "/cmd_vel (TwistStamped)" --> G
    G -- "/scan, /tf" --> R[RViz2]
```

1. The node subscribes to `/scan`.
2. It takes the closest valid reading in a front sector (about ±20°) and in two side sectors (about 30° to 90° left and right).
3. If the front distance is below `safe_distance`, it turns toward the side with more free space and keeps turning until the front is clear beyond `clear_distance`.
4. Otherwise it drives forward at `linear_speed`.
5. It publishes `geometry_msgs/TwistStamped` on `/cmd_vel`, which TurtleBot3 on Jazzy expects.

## Requirements

- Ubuntu 24.04 (native or WSL2)
- ROS 2 Jazzy
- TurtleBot3 simulation packages:

```bash
sudo apt install ros-jazzy-desktop ros-jazzy-turtlebot3-gazebo ros-jazzy-turtlebot3-msgs
```

## Build and run

```bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone https://github.com/unknownshetty/turtlebot3-obstacle-avoider.git obstacle_avoider
cd ~/ros2_ws
colcon build --packages-select obstacle_avoider
source install/setup.bash
export TURTLEBOT3_MODEL=burger
ros2 launch obstacle_avoider avoider.launch.py
```

Gazebo opens and the robot starts driving after 10 to 20 seconds.

## Parameters

| Parameter | Default | Meaning |
|---|---|---|
| `safe_distance` | 0.5 m | Start turning when something is closer than this |
| `clear_distance` | 0.8 m | Stop turning when the front is clear beyond this |
| `linear_speed` | 0.15 m/s | Forward speed |
| `angular_speed` | 0.8 rad/s | Turning speed |

Set at launch:

```bash
ros2 launch obstacle_avoider avoider.launch.py safe_distance:=0.8
```

Change while running:

```bash
ros2 param set /obstacle_avoider safe_distance 0.35
```

## Visualize in RViz2

With the simulation running:

```bash
rviz2 -d ~/ros2_ws/src/obstacle_avoider/rviz/avoider.rviz --ros-args -p use_sim_time:=true
```

## Project structure

```
obstacle_avoider/
├── obstacle_avoider/avoider_node.py   # the avoidance node
├── launch/avoider.launch.py           # starts Gazebo and the node
├── config/avoider_params.yaml         # default parameters
├── rviz/avoider.rviz                  # RViz2 layout
├── package.xml
└── setup.py
```

## Notes for WSL2

Tested on WSL2 with Ubuntu 24.04. If Gazebo or RViz2 crashes with a segmentation fault, make sure `GALLIUM_DRIVER=d3d12` is not set, because software rendering was the stable option on the test machine.

## Future work

- Navigation with Nav2 and SLAM mapping
- Smoother control with a PID or potential-field approach
- Unit tests for the sector logic
- Camera-based obstacle detection

## License

MIT
