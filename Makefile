COMPOSE_SIM := docker/docker-compose.sim.yaml
COMPOSE_DEV := docker/docker-compose.dev.yaml
PROJECT_SIM := uav_sim
PROJECT_DEV := uav_dev
PROJECT_STACK := uav_stack
BASE_IMAGE := uav-base
STACK_RVIZ_PROFILE := $(if $(filter true,$(LOCALIZATION)),--profile rviz)

.PHONY: base_image base_rebuild sim_up sim_down sim_reboot dev_up dev_down dev_reboot dev_logs stack_up stack_down stack_reboot test_system

base_image:
	docker image inspect $(BASE_IMAGE):latest >/dev/null 2>&1 || docker build -t $(BASE_IMAGE):latest -f docker/Dockerfile.base .

base_rebuild:
	docker build -t $(BASE_IMAGE):latest -f docker/Dockerfile.base .

sim_up: base_image
	docker compose -p $(PROJECT_SIM) -f $(COMPOSE_SIM) up --detach

sim_down:
	docker compose -p $(PROJECT_SIM) -f $(COMPOSE_SIM) down

sim_reboot: sim_down sim_up

dev_up: base_image
	docker compose -p $(PROJECT_DEV) -f $(COMPOSE_DEV) up --build --detach

dev_down:
	docker compose -p $(PROJECT_DEV) -f $(COMPOSE_DEV) down

dev_reboot: dev_down dev_up

dev_logs:
	docker compose -p $(PROJECT_DEV) -f $(COMPOSE_DEV) logs --follow autonomy_stack

stack_up: base_image
	docker compose -p $(PROJECT_STACK) -f $(COMPOSE_SIM) -f $(COMPOSE_DEV) $(STACK_RVIZ_PROFILE) up --build --detach

stack_down:
	docker compose -p $(PROJECT_STACK) -f $(COMPOSE_SIM) -f $(COMPOSE_DEV) --profile rviz down

stack_reboot: stack_down stack_up

test_system: base_image
	docker compose -p $(PROJECT_DEV) -f $(COMPOSE_DEV) build
	docker run --rm \
		-e ROS_DOMAIN_ID=72 \
		-e RMW_IMPLEMENTATION=rmw_fastrtps_cpp \
		uav-dev:latest bash -lc \
		"source /opt/ros/humble/setup.bash && \
		 source /opt/uav_ws/install/setup.bash && \
		 cd /opt/uav_ws && \
		 colcon test --event-handlers console_direct+ && \
		 colcon test-result --verbose"
	python3 scripts/run_system_sitl_tests.py
