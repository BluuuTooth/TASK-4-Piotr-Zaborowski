import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory('turtlebot3_speed_zones')
    tb3_nav = get_package_share_directory('turtlebot3_navigation2')

    nav2_params = os.path.join(pkg, 'config', 'nav2_speed_params.yaml')
    speed_params = os.path.join(pkg, 'config', 'speed_filter_params.yaml')

    filter_mask_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='filter_mask_server',
        output='screen',
        parameters=[speed_params, {
            'yaml_filename': LaunchConfiguration('mask'),
            'use_sim_time': True
        }])

    filter_info_server = Node(
        package='nav2_map_server',
        executable='costmap_filter_info_server',
        name='costmap_filter_info_server',
        output='screen',
        parameters=[speed_params, {'use_sim_time': True}])

    speed_lifecycle = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_speed',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'autostart': True,
            'node_names': ['filter_mask_server', 'costmap_filter_info_server'],
        }])

    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(tb3_nav, 'launch', 'navigation2.launch.py')),
        launch_arguments={
            'params_file': LaunchConfiguration('params_file'),
            'map': LaunchConfiguration('map'),
            'use_sim_time': 'True',
        }.items())

    return LaunchDescription([
        DeclareLaunchArgument(
            'params_file', default_value=nav2_params,
            description='Nav2 params with the speed filter in the costmaps'),
        DeclareLaunchArgument(
            'map', default_value=os.path.join(tb3_nav, 'map', 'map.yaml'),
            description='Navigation map'),
        DeclareLaunchArgument(
            'mask', default_value=os.path.join(pkg, 'masks', 'speed_mask.yaml'),
            description='Speed limit mask'),

        filter_mask_server,
        filter_info_server,
        speed_lifecycle,
        nav2,
    ])