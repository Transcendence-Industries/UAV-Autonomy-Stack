from glob import glob
import os

from setuptools import setup

package_name = "autonomy_support"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package_name}"]),
        (f"share/{package_name}", ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
        (os.path.join("share", package_name, "config"), glob("config/*.yaml")),
    ],
    install_requires=["setuptools"],
    tests_require=["pytest"],
    zip_safe=True,
    maintainer="UAV Autonomy Stack",
    maintainer_email="maintainer@example.com",
    description="Support nodes for the UAV autonomy stack",
    license="MIT",
    entry_points={
        "console_scripts": [
            "safety_manager = autonomy_support.safety_manager:main",
            "telemetry_node = autonomy_support.telemetry_node:main",
            "visualization_node = autonomy_support.visualization_node:main",
        ],
    },
)
