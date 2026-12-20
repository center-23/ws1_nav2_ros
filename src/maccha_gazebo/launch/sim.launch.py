"""Gazeboを起動し、まっちゃを部屋に置く（maccha_bringupから呼ばれる）."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import IfElseSubstitution, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('maccha_gazebo')
    world = PathJoinSubstitution([share, 'worlds', 'room.sdf'])
    # -r: 起動と同時に再生、-s: 画面なし
    options = IfElseSubstitution(LaunchConfiguration('gz_gui'), '-r ', '-r -s ')

    return LaunchDescription([
        DeclareLaunchArgument(
            'gz_gui', default_value='true', description='falseならGazeboの画面を出さない（軽くなる）'),
        IncludeLaunchDescription(
            PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py']),
            launch_arguments={
                'gz_args': [options, world],
                'on_exit_shutdown': 'true',
            }.items(),
        ),
        Node(
            package='ros_gz_sim',
            executable='create',
            arguments=['-topic', 'robot_description', '-name', 'maccha', '-z', '0.01'],
        ),
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            parameters=[{
                'config_file': PathJoinSubstitution([share, 'config', 'bridge.yaml']),
                'use_sim_time': True,
            }],
        ),
    ])
