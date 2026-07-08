from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([

        Node(
            package='my_robot_pkg',
            executable='publisher_node',
            name='sensor_publisher',
            output='screen',
            parameters=[{
                'use_sim_time': False
            }]
        ),

        Node(
            package='my_robot_pkg',
            executable='subscriber_node',
            name='sensor_subscriber',
            output='screen',
            parameters=[{
                'use_sim_time': False
            }]
        ),

        Node(
            package='my_robot_pkg',
            executable='inspection_server',
            name='inspection_server',
            output='screen',
        ),
    ])
