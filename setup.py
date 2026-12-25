import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'turtlebot3_speed_zones'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'masks'), glob('masks/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='bluu',
    maintainer_email='lewzaborowski@gmail.com',
    description='Speed restricted zones for TurtleBot3 using the Nav2 speed costmap filter',
    license='Apache-2.0',
    extras_require={'test': ['pytest']},
    entry_points={'console_scripts': []},
)
