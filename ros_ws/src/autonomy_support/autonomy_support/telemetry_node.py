import time

import rclpy
from autonomy_interfaces.msg import MissionStatus, SafetyStatus, VehicleState
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from rclpy.node import Node


class TelemetryNode(Node):
    def __init__(self):
        super().__init__("telemetry_node")
        self.sources = {}
        self.create_subscription(
            VehicleState, "vehicle/state",
            lambda msg: self._record("vehicle", msg), 10
        )
        self.create_subscription(
            MissionStatus, "mission/status",
            lambda msg: self._record("mission", msg), 10
        )
        self.create_subscription(
            SafetyStatus, "safety/status",
            lambda msg: self._record("safety", msg), 10
        )
        self.publisher = self.create_publisher(
            DiagnosticArray, "telemetry/diagnostics", 10
        )
        self.create_timer(1.0, self._publish)

    def _record(self, name, msg):
        self.sources[name] = (time.monotonic(), msg)

    def _publish(self):
        now = time.monotonic()
        status = DiagnosticStatus()
        status.name = "autonomy_stack"
        status.hardware_id = "simulation"
        status.level = DiagnosticStatus.OK
        status.message = "nominal"

        values = []
        for name in ("vehicle", "mission", "safety"):
            received_at, msg = self.sources.get(name, (None, None))
            age = float("inf") if received_at is None else now - received_at
            values.append(KeyValue(key=f"{name}_age_sec", value=f"{age:.3f}"))
            if msg is None or age > 2.0:
                status.level = max(status.level, DiagnosticStatus.ERROR)
                status.message = f"{name} source unavailable"

        safety = self.sources.get("safety", (None, None))[1]
        if safety and safety.severity > SafetyStatus.NOMINAL:
            status.level = max(
                status.level,
                DiagnosticStatus.ERROR
                if safety.severity == SafetyStatus.CRITICAL
                else DiagnosticStatus.WARN,
            )
            status.message = ",".join(safety.active_reasons) or "safety degraded"

        mission = self.sources.get("mission", (None, None))[1]
        if mission:
            values.append(
                KeyValue(key="mission_state", value=mission.state_name)
            )
        status.values = values

        msg = DiagnosticArray()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.status = [status]
        self.publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = TelemetryNode()
    rclpy.spin(node)
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
