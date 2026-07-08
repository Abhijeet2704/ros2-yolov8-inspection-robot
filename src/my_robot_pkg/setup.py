from setuptools import find_packages, setup

package_name = 'my_robot_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
    ('share/ament_index/resource_index/packages',
        ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', ['launch/robot_system.launch.py']),
],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='abhijeet',
    maintainer_email='abhijeet@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
                'publisher_node = my_robot_pkg.publisher_node:main',
                'subscriber_node =my_robot_pkg.subscriber_node:main',
                'inspection_server = my_robot_pkg.inspection_server:main',
                'inspection_client = my_robot_pkg.inspection_client:main',
                'tf2_broadcaster = my_robot_pkg.tf2_broadcaster:main',
                'yolo_detection_node = my_robot_pkg.yolo_detection_node:main', ],
    },
)
