#!/bin/bash

set -e

echo "🚀 Setting up GPT-Enhanced Creditworthiness Analysis System"

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker and try again."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose and try again."
        exit 1
    fi
    
    print_success "Prerequisites check completed"
}

# Setup environment variables
setup_environment() {
    print_status "Setting up environment variables..."
    
    if [ ! -f "backend/.env" ]; then
        print_status "Creating backend/.env from template..."
        cp backend/.env.example backend/.env
        
        print_warning "Please edit backend/.env and add your API keys:"
        print_warning "  - OPENAI_API_KEY: Get from https://platform.openai.com/api-keys"
        print_warning "  - NEWSAPI_KEY: Get from https://newsapi.org/register"
        
        read -p "Press Enter to continue after updating the .env file..."
    fi
    
    print_success "Environment variables configured"
}

# Build and start services
start_services() {
    print_status "Building and starting services..."
    
    # Build services
    docker-compose build
    
    # Start services
    docker-compose up -d
    
    print_status "Waiting for services to be ready..."
    sleep 30
    
    print_success "All services started"
}

# Main execution
main() {
    echo "=========================================="
    echo "GPT-Enhanced Creditworthiness Analyzer"
    echo "=========================================="
    echo
    
    case "${1:-setup}" in
        "setup")
            check_prerequisites
            setup_environment
            start_services
            print_success "Setup completed successfully!"
            echo
            echo "🌟 Your application is running at:"
            echo "   Frontend: http://localhost:3000"
            echo "   Backend API: http://localhost:8000"
            echo "   API Docs: http://localhost:8000/docs"
            echo "   Weaviate: http://localhost:8080"
            ;;
        "stop")
            print_status "Stopping services..."
            docker-compose down
            print_success "Services stopped"
            ;;
        "clean")
            print_status "Cleaning up..."
            docker-compose down -v
            docker system prune -f
            print_success "Cleanup completed"
            ;;
        *)
            echo "Usage: $0 {setup|stop|clean}"
            exit 1
            ;;
    esac
}

main "$@"
