# Overview
I would strongly bias the reading list toward:

1. Official documentation (highest ROI)
2. A few seminal papers
3. PX4/ROS2 ecosystem tutorials
4. Short robotics concepts articles

Avoid getting lost in academic rabbit holes until Month 4+.

---

# Week 1 — ROS2, PX4 & System Architecture

### Goal

Understand how the entire stack fits together.

### Reading

#### ROS2 Concepts

- [ROS 2 Concepts Overview](https://docs.ros.org/en/humble/Concepts.html?utm_source=chatgpt.com)

Read:
- Nodes
- Topics
- Services
- Actions

#### PX4 Architecture

- [PX4 System Architecture](https://docs.px4.io/main/en/concept/architecture.html?utm_source=chatgpt.com)

Focus on:
- modules
- uORB
- commander
- estimator

#### DDS & uXRCE-DDS

- [PX4 ROS 2 User Guide](https://docs.px4.io/main/en/ros2/user_guide.html?utm_source=chatgpt.com)

Focus on:
- PX4 ↔ ROS2 bridge
- uXRCE-DDS Agent

---

# Week 2 — Mission Logic & State Machines

### Goal

Learn how autonomy software is structured.

### Reading

#### State Machines

- [State Machine Design Pattern](https://refactoring.guru/design-patterns/state?utm_source=chatgpt.com)

#### ROS2 Actions

- [ROS2 Actions Tutorial](https://docs.ros.org/en/humble/Tutorials/Intermediate/Writing-an-Action-Server-Client/Py.html?utm_source=chatgpt.com)

### Optional

Search YouTube:
- "Behavior Trees vs Finite State Machines Robotics"

(very common interview topic)

---

# Week 3 — Robotics Software Architecture

### Goal

Learn how professional robotics systems are decomposed.

### Reading

#### ROS2 Design

- [ROS 2 Design Articles](https://design.ros2.org/?utm_source=chatgpt.com)

Read:
- Node lifecycle
- Managed nodes

#### System Architecture

Skim:
- Mission layer
- Planning layer
- Control layer

from:
- [Autonomous Mobile Robot Software Architecture (Nav2)](https://docs.nav2.org/concepts/index.html?utm_source=chatgpt.com)

---

# Week 4 — Safety Engineering

### Goal

Think like an autonomy engineer.

### Reading

#### PX4 Failsafes

- [PX4 Safety and Failsafes](https://docs.px4.io/main/en/config/safety.html?utm_source=chatgpt.com)

#### Geofencing

- [PX4 Geofence Documentation](https://docs.px4.io/main/en/flying/geofence.html?utm_source=chatgpt.com)

### Learn

Ask yourself:

> "What should the drone do if anything fails?"

That mindset is extremely valuable.

---

# Week 5 — State Estimation

### Goal

Understand localization.

### Reading

#### Excellent Intro

- [Robot Localization Package Overview](https://docs.ros.org/en/noetic/api/robot_localization/html/index.html?utm_source=chatgpt.com)

#### EKF Basics

- [Kalman and Bayesian Filters in Python](https://rlabbe.github.io/Kalman-and-Bayesian-Filters-in-Python/?utm_source=chatgpt.com)

Read:
- Introduction
- Kalman intuition

Not the whole book.

---

# Week 6 — Visual-Inertial Odometry

### Goal

Understand GPS-denied localization.

### Reading

#### RTAB-Map

- [RTAB-Map Documentation](https://introlab.github.io/rtabmap/?utm_source=chatgpt.com)

#### Paper

- ORB-SLAM3

Read:
- Introduction only
- Contributions section

Don't read the math.

---

# Week 7 — Mapping

### Goal

Learn occupancy maps.

### Reading

#### OctoMap

- [OctoMap Project Page](https://octomap.github.io/?utm_source=chatgpt.com)

Read:
- Motivation
- Probabilistic occupancy

#### Occupancy Grids

- Occupancy Grids

Read summary/introduction only.

This paper influenced almost all modern mapping systems.

---

# Week 8 — Robust Autonomy

### Goal

Handle failures gracefully.

### Reading

#### NASA Concepts

Search:
- "Fault Management for Autonomous Systems NASA"

Focus on:
- degraded modes
- graceful recovery

### Learn

Difference between:
- fail-safe
- fail-operational
- emergency mode

---

# Week 9 — Frontier Exploration

### Goal

Understand autonomous exploration.

### Reading

#### Classic Paper

- Frontier-Based Exploration

Read:
- Abstract
- Introduction
- Figures

This single paper basically created frontier exploration.

---

# Week 10 — Path Planning

### Goal

Understand why planners differ.

### Reading

#### A*

- [Red Blob Games A- Guide](https://www.redblobgames.com/pathfinding/a-star/introduction.html?utm_source=chatgpt.com)

Probably the best A- explanation online.

#### RRT*

- RRT*

Read:
- Motivation
- Figures

---

# Week 11 — Dynamic Planning

### Goal

Learn replanning.

### Reading

#### Nav2 Planning Concepts

- [Nav2 Planner Concepts](https://docs.nav2.org/concepts/index.html?utm_source=chatgpt.com)

Focus on:
- global planner
- local planner
- costmaps

---

# Week 12 — Exploration Benchmarking

### Goal

Think like a researcher.

### Reading

#### Metrics

Read:
- coverage
- exploration efficiency
- localization error

Good source:

- [Open Robotics Navigation Metrics Discussions](https://discourse.openrobotics.org/?utm_source=chatgpt.com)

---

# Week 13 — Telemetry & Observability

### Goal

Learn production-system thinking.

### Reading

#### Foxglove

- [Foxglove Documentation](https://docs.foxglove.dev/?utm_source=chatgpt.com)

#### Distributed Systems

Read article:
- "Observability vs Monitoring"

Very relevant to robotics.

---

# Week 14 — Testing

### Goal

Learn engineering rigor.

### Reading

#### Google Testing Blog

- [Google Testing Blog](https://testing.googleblog.com/?utm_source=chatgpt.com)

#### ROS Testing

- [ROS 2 Testing Documentation](https://docs.ros.org/en/humble/Tutorials/Intermediate/Testing/Testing-Main.html?utm_source=chatgpt.com)

---

# Week 15 — Documentation

### Goal

Learn how senior engineers communicate.

### Reading

#### Architecture Decision Records

- [ADR GitHub Repository](https://github.com/joelparkerhenderson/architecture-decision-record?utm_source=chatgpt.com)

Read:
- What ADRs are
- Why they matter

---

# Week 16 — Sim-to-Real

### Goal

Understand the biggest challenge in robotics.

### Reading

#### NVIDIA

- [NVIDIA Sim-to-Real Overview](https://developer.nvidia.com/isaac-sim?utm_source=chatgpt.com)

Focus on:
- domain randomization
- sensor noise
- latency

---

# Weeks 17–20 — Tracking

### Reading Sequence

Week 17:
- YOLO overview paper (abstract only)

Week 18:
- SORT

Week 19:
- Kalman Filter chapter from Labbe

Week 20:
- Read your own benchmark results and analyze failures

This is more valuable than additional papers.

---

# Weeks 21–24 — Multi-Agent Systems

### Week 21

Read:
- ROS2 namespaces
- ROS2 multi-robot tutorials

### Week 22

Read:
- MRTA overview material

### Week 23

Read:
- consensus algorithms overview
- communication failures in robotics

### Week 24

Read:
- your own architecture docs
- your ADRs
- your benchmark reports

Treat your project as a real product review.
