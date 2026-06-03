COMPOSE_SIM := docker/docker-compose.sim.yaml
COMPOSE_DEV := docker/docker-compose.dev.yaml
PROJECT_SIM := uav_sim
PROJECT_DEV := uav_dev
PROJECT_STACK := uav_stack
BASE_IMAGE := uav-base

.PHONY: base_image base_rebuild sim_up sim_down sim_reboot dev_up dev_down dev_reboot dev_logs stack_up stack_down stack_reboot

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
	docker compose -p $(PROJECT_DEV) -f $(COMPOSE_DEV) logs --follow mission_manager

stack_up: base_image
	docker compose -p $(PROJECT_STACK) -f $(COMPOSE_SIM) -f $(COMPOSE_DEV) up --build --detach

stack_down:
	docker compose -p $(PROJECT_STACK) -f $(COMPOSE_SIM) -f $(COMPOSE_DEV) down

stack_reboot: stack_down stack_up
