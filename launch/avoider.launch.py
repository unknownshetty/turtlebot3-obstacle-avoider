import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg_dir = get_package_share_directory('obstacle_avoider')
    tb3_dir = get_package_share_directory('turtlebot3_gazebo')
    params_file = os.path.join(pkg_dir, 'config', 'avoider_params.yaml')

    # Command-line option: ros2 launch ... safe_distance:=0.7
    safe_distance_arg = DeclareLaunchArgument(
        'safe_distance', default_value='0.5',
        description='Distance (m) at which the robot starts turning')

    # Start the TurtleBot3 simulation
    simulation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(tb3_dir, 'launch', 'turtlebot3_world.launch.py')))

    # Start our obstacle avoider with settings from the YAML file
    avoider = Node(
        package='obstacle_avoider',
        executable='avoider',
        name='obstacle_avoider',
        output='screen',
        parameters=[
            params_file,
            {'safe_distance': ParameterValue(
                LaunchConfiguration('safe_distance'), value_type=float)},
        ],
    )

    return LaunchDescription([safe_distance_arg, simulation, avoider])
