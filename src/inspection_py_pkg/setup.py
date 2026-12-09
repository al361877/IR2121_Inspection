from setuptools import find_packages, setup
import os
from glob import glob
package_name = 'inspection_py_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'config'), glob('inspection_py_pkg/config_ubis.txt')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='raulgarvicascos',
    maintainer_email='raul.garvi.cascos@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            "my_listener = inspection_py_pkg.my_listener:main",
            "my_publisher = inspection_py_pkg.my_publisher:main",
            "publish_goal_pose = inspection_py_pkg.publish_goal_pose:main"
        ],
    },
)
