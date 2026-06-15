from glob import glob
import os

from setuptools import setup


package_name = "autonomy_integration_tests"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        (
            "share/ament_index/resource_index/packages",
            [f"resource/{package_name}"],
        ),
        (f"share/{package_name}", ["package.xml"]),
        (os.path.join("share", package_name, "config"), glob("config/*.yaml")),
    ],
    install_requires=["setuptools"],
    tests_require=["pytest"],
    zip_safe=True,
    maintainer="UAV Autonomy Stack",
    maintainer_email="maintainer@example.com",
    description="Automated ROS and SITL integration tests",
    license="MIT",
    entry_points={
        "console_scripts": [
            "fake_px4 = autonomy_integration_tests.fake_px4:main",
            "sitl_probe = autonomy_integration_tests.sitl_probe:main",
        ],
    },
)
