"""まっちゃを起動する。sim:=trueでGazebo、sim:=falseで実機."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    sim = LaunchConfiguration('sim')
    use_sim_time = ParameterValue(sim, value_type=bool)
    xacro_file = PathJoinSubstitution(
        [FindPackageShare('maccha_description'), 'urdf', 'maccha.urdf.xacro'])

    return LaunchDescription([
        DeclareLaunchArgument(
            'sim', default_value='true', choices=['true', 'false'],
            description='true: Gazebo / false: 実機'),
        DeclareLaunchArgument('rviz', default_value='true', description='rviz2を開くか'),
        DeclareLaunchArgument(
            'rviz_config',
            default_value=PathJoinSubstitution(
                [FindPackageShare('maccha_bringup'), 'rviz', 'bringup.rviz']),
            description='rviz2の設定ファイル'),
        DeclareLaunchArgument(
            'gz_gui', default_value='true', description='falseならGazeboの画面を出さない（軽くなる）'),

        # シミュレーションと実機で共通
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{
                'robot_description': ParameterValue(
                    Command(['xacro ', xacro_file, ' sim:=', sim]), value_type=str),
                'use_sim_time': use_sim_time,
            }],
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', LaunchConfiguration('rviz_config')],
            parameters=[{'use_sim_time': use_sim_time}],
            condition=IfCondition(LaunchConfiguration('rviz')),
        ),

        # シミュレーションだけ
        IncludeLaunchDescription(
            PathJoinSubstitution([FindPackageShare('maccha_gazebo'), 'launch', 'sim.launch.py']),
            launch_arguments={'gz_gui': LaunchConfiguration('gz_gui')}.items(),
            condition=IfCondition(sim),
        ),

        # 実機だけ。モーターとLIDARのドライバは、実機を動かす段階でここに足す
        LogInfo(
            msg='実機モード: モーターとLIDARのドライバは未実装です（モデルの配信だけ行います）',
            condition=UnlessCondition(sim)),
    ])
