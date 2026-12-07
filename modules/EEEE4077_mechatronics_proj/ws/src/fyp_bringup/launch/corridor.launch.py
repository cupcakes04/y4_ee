"""Step 3: robot in the generated corridor world.

Generates the world from the knobs (launch arguments), writes it to a temp file,
then starts fyp_description's sim.launch.py with it.

Run:   ros2 launch fyp_bringup corridor.launch.py aisle_width:=1.0 square_side:=1.3
Park:  ... x:=4.0           (robot spawn position, for the visibility test)
"""
import importlib.util
import os
import tempfile

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def _generator():
    path = os.path.join(get_package_share_directory('fyp_bringup'), 'scripts', 'make_world.py')
    spec = importlib.util.spec_from_file_location('make_world', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GEN = _generator()
KNOBS = list(GEN.Knobs.__dataclass_fields__)  # every knob becomes a launch argument


def _generate_and_launch(context):
    values = {k: LaunchConfiguration(k).perform(context) for k in KNOBS}
    knobs = GEN.knobs_from_dict(values)
    # one file per launch (pid), so parallel runs (M2 batches) can't overwrite each other's world
    out = os.path.join(tempfile.gettempdir(), f'fyp_corridor_{os.getpid()}.sdf')
    with open(out, 'w') as f:
        f.write(GEN.world_sdf(knobs))
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('fyp_description'), 'launch', 'sim.launch.py')),
        launch_arguments={
            'world': out,
            'gui': LaunchConfiguration('gui'),
            'rviz': LaunchConfiguration('rviz'),
            'x': LaunchConfiguration('x'),
            'y': LaunchConfiguration('y'),
            'yaw': LaunchConfiguration('yaw'),
        }.items(),
    )
    return [LogInfo(msg=f'corridor world written to {out}'), sim]


def generate_launch_description():
    defaults = GEN.Knobs()
    args = [DeclareLaunchArgument(k, default_value=str(getattr(defaults, k))) for k in KNOBS]
    args += [
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='false'),
        DeclareLaunchArgument('x', default_value='0.0', description='robot spawn x (m)'),
        DeclareLaunchArgument('y', default_value='0.0', description='robot spawn y (m)'),
        DeclareLaunchArgument('yaw', default_value='0.0', description='robot spawn yaw (rad)'),
    ]
    return LaunchDescription(args + [OpaqueFunction(function=_generate_and_launch)])
