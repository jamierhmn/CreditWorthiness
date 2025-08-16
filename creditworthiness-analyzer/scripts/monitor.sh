#!/bin/bash

LOGFILE="monitoring.log"
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_with_timestamp() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a $LOGFILE
}

check_service() {
    local service_name=$1
    local url=$2
    local expected_status=${3:-200}
    
    if response=$(curl -s -o /dev/null -w "%{http_code}" "$url" 2>/dev/null); then
        if [ "$response" = "$expected_status" ]; then
            echo -e "${GREEN}✓${NC} $service_name is healthy (HTTP $response)"
            return 0
        else
            echo -e "${YELLOW}⚠${NC} $service_name returned HTTP $response"
            log_with_timestamp "WARNING: $service_name returned HTTP $response"
            return 1
        fi
    else
        echo -e "${RED}✗${NC} $service_name is unreachable"
        log_with_timestamp "ERROR: $service_name is unreachable"
        return 1
    fi
}

check_docker_service() {
    local service_name=$1
    
    if docker-compose ps "$service_name" | grep -q "Up"; then
        echo -e "${GREEN}✓${NC} Docker service $service_name is running"
        return 0
    else
        echo -e "${RED}✗${NC} Docker service $service_name is not running"
        log_with_timestamp "ERROR: Docker service $service_name is not running"
        return 1
    fi
}

main() {
    echo "=========================================="
    echo "System Health Monitor"
    echo "$(date)"
    echo "=========================================="
    echo
    
    case "${1:-status}" in
        "status")
            echo "Service Status:"
            echo "==============="
            check_docker_service "weaviate"
            check_docker_service "redis"
            check_docker_service "backend"
            check_docker_service "frontend"
            echo
            
            echo "Health Checks:"
            echo "============="
            check_service "Weaviate" "http://localhost:8080/v1/.well-known/ready"
            check_service "Backend API" "http://localhost:8000/health"
            check_service "Frontend" "http://localhost:3000"
            echo
            ;;
        *)
            echo "Usage: $0 {status}"
            exit 1
            ;;
    esac
}

main "$@"
