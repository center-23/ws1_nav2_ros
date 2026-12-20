"""まっちゃを起動し、slam_toolboxで地図を作る。sim:=falseで実機."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('maccha_bringup')
    sim = LaunchConfiguration('sim')

    return LaunchDescription([
        DeclareLaunchArgument(
            'sim', default_value='true', choices=['true', 'false'],
            description='true: Gazebo / false: 実機'),
        DeclareLaunchArgument('rviz', default_value='true', description='rviz2を開くか'),
        DeclareLaunchArgument(
            'gz_gui', default_value='true', description='falseならGazeboの画面を出さない（軽くなる）'),

        IncludeLaunchDescription(
            PathJoinSubstitution([share, 'launch', 'bringup.launch.py']),
            launch_arguments={
                'sim': sim,
                'rviz': LaunchConfiguration('rviz'),
                'rviz_config': PathJoinSubstitution([share, 'rviz', 'slam.rviz']),
                'gz_gui': LaunchConfiguration('gz_gui'),
            }.items(),
        ),
        IncludeLaunchDescription(
            PathJoinSubstitution(
                [FindPackageShare('slam_toolbox'), 'launch', 'online_async_launch.py']),
            launch_arguments={
                'slam_params_file': PathJoinSubstitution([share, 'config', 'slam.yaml']),
                'use_sim_time': sim,
            }.items(),
        ),
    ])
