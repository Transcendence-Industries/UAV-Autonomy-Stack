from setuptools import setup
from glob import glob
import os

package_name = "mission_manager"

setup(
    name=package_name,
    version="0.0.1",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages",
         [f"resource/{package_name}"]),
        (f"share/{package_name}", ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
        (os.path.join("share", package_name, "configs"), glob("configs/*.yaml")),
    ],
    install_requires=["setuptools", "pyyaml"],
    tests_require=["pytest"],
    zip_safe=True,
    maintainer="your_name",
    maintainer_email="your_email@example.com",
    description="Mission manager for UAV autonomy stack",
    license="MIT",
    entry_points={
        "console_scripts": [
            "mission_manager_node = mission_manager.mission_manager_node:main",
        ],
    },
)
