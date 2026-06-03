FROM mcr.microsoft.com/devcontainers/base:ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=en_US.UTF-8
ENV LC_ALL=en_US.UTF-8

SHELL ["/bin/bash", "-c"]

### Install base tools ###
RUN apt update && apt install -y \
    git curl wget gnupg2 lsb-release locales \
    software-properties-common build-essential cmake python3-pip \
 && locale-gen en_US en_US.UTF-8 \
 && update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8 \
 && rm -rf /var/lib/apt/lists/*

### PX4 Autopilot (v1.17.0) ###
RUN git clone -b v1.17.0 https://github.com/PX4/PX4-Autopilot.git /opt/PX4-Autopilot --recursive
RUN cd /opt/PX4-Autopilot && bash ./Tools/setup/ubuntu.sh
RUN cd /opt/PX4-Autopilot && make px4_sitl

### ROS2 (Humble) ###
RUN add-apt-repository universe -y \
 && curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
    -o /usr/share/keyrings/ros-archive-keyring.gpg \
 && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu jammy main" \
    > /etc/apt/sources.list.d/ros2.list \
 && apt update \
 && apt install -y ros-humble-desktop ros-dev-tools \
 && rm -rf /var/lib/apt/lists/*
RUN echo "source /opt/ros/humble/setup.bash" >> /etc/bash.bashrc
RUN pip3 install -U empy==3.3.4 pyros-genmsg setuptools
RUN rosdep init || true && rosdep update

### Micro-XRCE-DDS-Agent (v2.4.3) ###
RUN git clone -b v2.4.3 https://github.com/eProsima/Micro-XRCE-DDS-Agent.git /opt/Micro-XRCE-DDS-Agent \
 && mkdir -p /opt/Micro-XRCE-DDS-Agent/build \
 && cd /opt/Micro-XRCE-DDS-Agent/build \
 && cmake .. \
 && make -j$(nproc) \
 && make install \
 && ldconfig /usr/local/lib

### Fix Python dependencies ###
RUN pip3 install setuptools==70.3.0

### Fix directory permissions ###
RUN chown -R vscode:vscode /opt/PX4-Autopilot \
 && chown -R vscode:vscode /opt/Micro-XRCE-DDS-Agent
