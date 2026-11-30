#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
COMPOSE = ROOT / "docker" / "docker-compose.test.yaml"
PROJECT = "uav_system_test"
ENV = {
    **os.environ,
    "ROS_DOMAIN_ID": os.environ.get("SYSTEM_TEST_ROS_DOMAIN_ID", "73"),
}


def run(command, *, check=True, capture=False):
    print("+", " ".join(str(part) for part in command), flush=True)
    return subprocess.run(
        [str(part) for part in command],
        cwd=ROOT,
        env=ENV,
        check=check,
        text=True,
        capture_output=capture,
    )


def compose(*args, check=True, capture=False):
    return run(
        ["docker", "compose", "-p", PROJECT, "-f", COMPOSE, *args],
        check=check,
        capture=capture,
    )


def probe(scenario):
    compose(
        "exec",
        "-T",
        "autonomy_stack",
        "bash",
        "-lc",
        "source /opt/ros/humble/setup.bash && "
        "source /opt/uav_ws/install/setup.bash && "
        f"ros2 run autonomy_integration_tests sitl_probe {scenario}",
    )


def restart_autonomy():
    compose("restart", "autonomy_stack")
    probe("wait_ready")


def recreate_stack():
    compose("down", "--remove-orphans", check=False)
    compose("up", "-d")
    probe("wait_ready")


def assert_px4_landed(timeout=45):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = compose(
            "exec",
            "-T",
            "px4_sitl",
            "bash",
            "-lc",
            "cd /opt/PX4-Autopilot && "
            "build/px4_sitl_default/bin/px4-listener "
            "vehicle_land_detected -n 1",
            check=False,
            capture=True,
        )
        output = (result.stdout + result.stderr).lower()
        if "landed: true" in output or "landed: 1" in output:
            return
        time.sleep(2)
    raise RuntimeError("PX4 did not report landed after onboard failsafe")


def kill_bridge():
    compose(
        "exec",
        "-T",
        "autonomy_stack",
        "pkill",
        "-TERM",
        "-f",
        "flight_controller_bridge",
    )


def collect_logs():
    log_dir = ROOT / "log" / "test-results"
    log_dir.mkdir(parents=True, exist_ok=True)
    result = compose("logs", "--no-color", check=False, capture=True)
    (log_dir / "system-sitl.log").write_text(
        result.stdout + result.stderr, encoding="utf-8"
    )


def main():
    failed = False
    try:
        recreate_stack()
        probe("rates_qos")
        probe("baseline")

        restart_autonomy()
        probe("pause_resume_abort")

        recreate_stack()
        probe("mission_failure")

        recreate_stack()
        probe("safety_failure")

        recreate_stack()
        probe("direct_land")

        recreate_stack()
        probe("observer_failures")

        recreate_stack()
        probe("prepare_active")
        compose("stop", "microdds_agent")
        probe("telemetry_loss")
        assert_px4_landed()

        recreate_stack()
        probe("prepare_active")
        kill_bridge()
        assert_px4_landed()
    except Exception as exc:
        failed = True
        print(f"System SITL test failure: {exc}", file=sys.stderr)
    finally:
        collect_logs()
        compose("down", "--remove-orphans", check=False)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
