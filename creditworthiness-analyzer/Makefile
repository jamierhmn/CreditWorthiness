.PHONY: setup dev test clean deploy backup restore monitor help

# Default target
help:
	@echo "GPT-Enhanced Creditworthiness Analysis System"
	@echo "============================================="
	@echo ""
	@echo "Available commands:"
	@echo "  setup     - Complete setup with Docker"
	@echo "  dev       - Setup development environment"
	@echo "  test      - Run all tests"
	@echo "  clean     - Clean up containers and volumes"
	@echo "  logs      - Show application logs"
	@echo "  help      - Show this help message"

setup:
	@./setup.sh setup

dev:
	@./setup.sh dev

test:
	@./setup.sh test

clean:
	@./setup.sh clean

logs:
	@docker-compose logs -f

status:
	@./scripts/monitor.sh status
