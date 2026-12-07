"""Step 2: robot in the test room.

Starts (merged graph, lessons/M1_02 section C):
  Gazebo (world)  ·  robot_state_publisher (URDF -> /robot_description, /tf_static, wheels on /tf)
  ros_gz_sim create (spawns the model from /robot_description)  ·  parameter_bridge (config/bridge.yaml)
  RViz2 (optional, rviz:=true)

Run:   ros2 launch fyp_description sim.launch.py
Drive: ros2 run teleop_twist_keyboard teleop_twist_keyboard
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg = get_package_share_directory('fyp_description')
    xacro_file = os.path.join(pkg, 'urdf', 'fyp_robot.urdf.xacro')
    bridge_config = os.path.join(pkg, 'config', 'bridge.yaml')

    world = LaunchConfiguration('world')
    gui = LaunchConfiguration('gui')

    # Gazebo: -r = start running (not paused). -s = server only (headless) when gui:=false.
    gz_gui = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': ['-r ', world]}.items(),
        condition=IfCondition(gui),
    )
    gz_headless = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': ['-r -s ', world]}.items(),
        condition=UnlessCondition(gui),
    )

    # Flow 1: xacro -> URDF text -> RSP
    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)
    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
        output='screen',
    )

    # Flow 1: spawn the model Gazebo reads from /robot_description. Root on the floor (+1 cm drop).
    # x, y, yaw: spawn pose in the world (step 3: park the robot for the visibility test).
    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', '-name', 'fyp_robot', '-z', '0.01',
                   '-x', LaunchConfiguration('x'), '-y', LaunchConfiguration('y'),
                   '-Y', LaunchConfiguration('yaw')],
        output='screen',
    )

    # Flows 2-4 + /clock
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{'config_file': bridge_config}],
        output='screen',
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(LaunchConfiguration('rviz')),
    )

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value=os.path.join(pkg, 'worlds', 'test_room.sdf')),
        DeclareLaunchArgument('gui', default_value='true', description='false = headless Gazebo'),
        DeclareLaunchArgument('rviz', default_value='false'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
        gz_gui,
        gz_headless,
        rsp,
        spawn,
        bridge,
        rviz,
    ])
