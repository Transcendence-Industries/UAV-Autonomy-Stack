from setuptools import setup

package_name = "flight_controller_bridge"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package_name}"]),
        (f"share/{package_name}", ["package.xml"]),
    ],
    install_requires=["setuptools"],
    tests_require=["pytest"],
    zip_safe=True,
    maintainer="UAV Autonomy Stack",
    maintainer_email="maintainer@example.com",
    description="PX4-facing bridge for the UAV autonomy stack",
    license="MIT",
    entry_points={
        "console_scripts": [
            "flight_controller_bridge = "
            "flight_controller_bridge.bridge_node:main",
        ],
    },
)
