"""まっちゃを起動し、保存した地図の中をNav2で走らせる。sim:=falseで実機."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('maccha_bringup')
    sim = LaunchConfiguration('sim')
    use_sim_time = {'use_sim_time': ParameterValue(sim, value_type=bool)}
    params = PathJoinSubstitution([share, 'config', 'nav2.yaml'])

    def nav_node(package, executable, extra=None, remappings=None):
        return Node(
            package=package, executable=executable, name=executable, output='screen',
            parameters=[params, use_sim_time, extra or {}], remappings=remappings or [])

    def lifecycle_manager(name, nodes):
        return Node(
            package='nav2_lifecycle_manager', executable='lifecycle_manager', name=name,
            output='screen',
            parameters=[use_sim_time, {'autostart': True, 'node_names': nodes}])

    # 速度の流れ: controller/behavior → cmd_vel_nav → velocity_smoother → cmd_vel_smoothed
    #             → collision_monitor → cmd_vel
    to_smoother = [('cmd_vel', 'cmd_vel_nav')]

    return LaunchDescription([
        DeclareLaunchArgument(
            'sim', default_value='true', choices=['true', 'false'],
            description='true: Gazebo / false: 実機'),
        DeclareLaunchArgument('rviz', default_value='true', description='rviz2を開くか'),
        DeclareLaunchArgument(
            'gz_gui', default_value='true', description='falseならGazeboの画面を出さない（軽くなる）'),
        DeclareLaunchArgument(
            'map', default_value=PathJoinSubstitution([share, 'maps', 'room.yaml']),
            description='読み込む地図（yaml）'),

        IncludeLaunchDescription(
            PathJoinSubstitution([share, 'launch', 'bringup.launch.py']),
            launch_arguments={
                'sim': sim,
                'rviz': LaunchConfiguration('rviz'),
                'rviz_config': PathJoinSubstitution([share, 'rviz', 'nav.rviz']),
                'gz_gui': LaunchConfiguration('gz_gui'),
            }.items(),
        ),

        # 地図と自己位置
        nav_node('nav2_map_server', 'map_server', {'yaml_filename': LaunchConfiguration('map')}),
        nav_node('nav2_amcl', 'amcl'),
        lifecycle_manager('lifecycle_manager_localization', ['map_server', 'amcl']),

        # 経路と走行
        nav_node('nav2_controller', 'controller_server', remappings=to_smoother),
        nav_node('nav2_planner', 'planner_server'),
        nav_node('nav2_behaviors', 'behavior_server', remappings=to_smoother),
        nav_node('nav2_velocity_smoother', 'velocity_smoother', remappings=to_smoother),
        nav_node('nav2_collision_monitor', 'collision_monitor'),
        nav_node('nav2_bt_navigator', 'bt_navigator', {
            'default_nav_to_pose_bt_xml': PathJoinSubstitution(
                [share, 'behavior_trees', 'navigate_to_pose_no_backup.xml']),
        }),
        lifecycle_manager('lifecycle_manager_navigation', [
            'controller_server', 'planner_server', 'behavior_server',
            'velocity_smoother', 'collision_monitor', 'bt_navigator']),
    ])
