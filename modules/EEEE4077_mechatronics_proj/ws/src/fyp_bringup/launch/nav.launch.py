"""Step 4: corridor sim + Nav2 (stock MPPI) = B0.

Merged graph: chapters/notes/lessons/M1_03_nav2_flows.md section C. Spec: M1_sim_nav2.md, Step 4 spec.

Starts:
  corridor.launch.py        world from the knobs -> Gazebo, robot, bridge (step 3)
  map_server + its own lifecycle manager   map from the SAME knobs (spec 2; flow 3 pick (b))
  static map -> odom        = the spawn pose (no AMCL, spec 5)
  navigation_launch.py      stock Nav2, all 10 servers, our params file (spec 6)
  RViz                      Nav2's default view (Nav2 Goal button, map display set to transient local)

Run:     ros2 launch fyp_bringup nav.launch.py
Critic:  ros2 launch fyp_bringup nav.launch.py critic:=true   (step 5; B0's params file is never edited)
Knobs:   ros2 launch fyp_bringup nav.launch.py people:=0 aisle_width:=1.0 x:=4.0
Goal:    RViz "Nav2 Goal", or  ros2 run fyp_bringup goal_check.py
"""
import importlib.util
import os
import tempfile

import yaml

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

BRINGUP = get_package_share_directory('fyp_bringup')
NAV2 = get_package_share_directory('nav2_bringup')


def _generator():
    path = os.path.join(BRINGUP, 'scripts', 'make_world.py')
    spec = importlib.util.spec_from_file_location('make_world', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GEN = _generator()
KNOBS = list(GEN.Knobs.__dataclass_fields__)


CRITIC = 'DynamicObstacleCritic'


def _with_critic(params_file):
    """Copy of the params with our critic appended to MPPI's list (step 5).

    B0's file stays byte-for-byte as it is (done-when 6): the critic only exists in a temp copy.
    """
    with open(params_file) as f:
        params = yaml.safe_load(f)
    follow = params['controller_server']['ros__parameters']['FollowPath']
    follow['critics'] = list(follow['critics']) + [CRITIC]
    follow[CRITIC] = {'enabled': True, 'cost_power': 1, 'cost_weight': 0.0}
    out = os.path.join(tempfile.gettempdir(), f'fyp_nav2_params_critic_{os.getpid()}.yaml')
    with open(out, 'w') as f:
        yaml.safe_dump(params, f, sort_keys=False)
    return out


def _launch(context):
    lc = lambda name: LaunchConfiguration(name).perform(context)  # noqa: E731
    knobs = GEN.knobs_from_dict({k: lc(k) for k in KNOBS})
    # Map from the same knobs as the world (corridor.launch.py writes the world in this same process).
    map_yaml = GEN.write_map(knobs, os.path.join(tempfile.gettempdir(), f'fyp_map_{os.getpid()}'))

    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(BRINGUP, 'launch', 'corridor.launch.py')),
        launch_arguments={**{k: lc(k) for k in KNOBS},
                          'gui': lc('gui'), 'rviz': 'false',
                          'x': lc('x'), 'y': lc('y'), 'yaw': lc('yaw')}.items(),
    )

    # Flow 3: the map server is not in navigation_launch.py's list -> own server + own manager.
    map_server = Node(
        package='nav2_map_server', executable='map_server', name='map_server', output='screen',
        parameters=[{'yaml_filename': map_yaml, 'use_sim_time': True}],
    )
    map_manager = Node(
        package='nav2_lifecycle_manager', executable='lifecycle_manager',
        name='lifecycle_manager_map', output='screen',
        parameters=[{'node_names': ['map_server'], 'autostart': True, 'use_sim_time': True}],
    )

    # Spec 5: no AMCL. map -> odom = where odom started = the spawn pose (P2, step 3).
    map_to_odom = Node(
        package='tf2_ros', executable='static_transform_publisher', name='map_to_odom',
        arguments=['--x', lc('x'), '--y', lc('y'), '--yaw', lc('yaw'),
                   '--frame-id', 'map', '--child-frame-id', 'odom'],
        parameters=[{'use_sim_time': True}],
    )

    # Spec 6: stock navigation_launch.py as is (10 servers); spec 1-4 live in our params file.
    params_file = lc('params_file')
    if lc('critic').lower() == 'true':
        params_file = _with_critic(params_file)
    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(NAV2, 'launch', 'navigation_launch.py')),
        launch_arguments={'use_sim_time': 'true', 'autostart': 'true',
                          'params_file': params_file}.items(),
    )

    rviz = Node(
        package='rviz2', executable='rviz2', output='log',
        arguments=['-d', os.path.join(NAV2, 'rviz', 'nav2_default_view.rviz')],
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(lc('rviz')),
    )
    return [LogInfo(msg=f'map written to {map_yaml}'),
            LogInfo(msg=f'Nav2 params: {params_file}'), sim, map_server, map_manager,
            map_to_odom, nav2, rviz]


def generate_launch_description():
    defaults = GEN.Knobs()
    args = [DeclareLaunchArgument(k, default_value=str(getattr(defaults, k))) for k in KNOBS]
    args += [
        DeclareLaunchArgument('gui', default_value='true', description='false = headless Gazebo'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('x', default_value='0.0', description='robot spawn x (m) = map -> odom'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
        DeclareLaunchArgument('params_file',
                              default_value=os.path.join(BRINGUP, 'config', 'nav2_params.yaml')),
        DeclareLaunchArgument('critic', default_value='false',
                              description='true = add our MPPI critic (temp params copy; B0 untouched)'),
    ]
    return LaunchDescription(args + [OpaqueFunction(function=_launch)])
