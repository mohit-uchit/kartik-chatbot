#!/bin/bash

# RAG Chatbot Deployment Script
# This script helps with various deployment options

set -e  # Exit on any error

echo "🚀 RAG Chatbot Deployment Helper"
echo "=================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "📖 Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not available. Please install Docker Compose."
    exit 1
fi

# Function to check if .env file exists and has GEMINI_API_KEY
check_env_file() {
    if [ ! -f ".env" ]; then
        echo "⚠️  .env file not found. Creating from template..."
        if [ -f ".env.example" ]; then
            cp .env.example .env
            echo "📝 Please edit .env file and add your GEMINI_API_KEY"
            echo "💡 Use: nano .env"
            read -p "Press Enter after you've added your API key..."
        else
            echo "❌ .env.example not found. Please create .env manually with GEMINI_API_KEY"
            exit 1
        fi
    fi
    
    if ! grep -q "GEMINI_API_KEY=" .env || grep -q "GEMINI_API_KEY=$" .env; then
        echo "⚠️  GEMINI_API_KEY not set in .env file"
        echo "📝 Please edit .env file and add your GEMINI_API_KEY"
        exit 1
    fi
    
    echo "✅ Environment configuration looks good"
}

# Function to deploy with Docker Compose
deploy_with_compose() {
    echo "🐳 Deploying with Docker Compose..."
    
    # Build and start services
    docker-compose up --build -d
    
    # Wait a moment for the service to start
    echo "⏳ Waiting for application to start..."
    sleep 10
    
    # Check if the container is running
    if docker-compose ps | grep -q "Up"; then
        echo "✅ Application deployed successfully!"
        echo "🌐 Access your application at: http://localhost:5000"
        echo "📊 View logs with: docker-compose logs -f"
        echo "⏹️  Stop with: docker-compose down"
    else
        echo "❌ Deployment failed. Checking logs..."
        docker-compose logs
        exit 1
    fi
}

# Function to deploy with direct Docker
deploy_with_docker() {
    echo "🐳 Deploying with Docker..."
    
    # Load environment variables
    source .env
    
    # Build image
    echo "🔨 Building Docker image..."
    docker build -t chatbot-kartik .
    
    # Stop and remove existing container if it exists
    docker stop chatbot-app 2>/dev/null || true
    docker rm chatbot-app 2>/dev/null || true
    
    # Run container
    echo "🚀 Starting container..."
    docker run -d \
        --name chatbot-app \
        --restart unless-stopped \
        -p 5000:5000 \
        -e GEMINI_API_KEY="$GEMINI_API_KEY" \
        chatbot-kartik
    
    # Wait a moment for the service to start
    echo "⏳ Waiting for application to start..."
    sleep 10
    
    # Check if container is running
    if docker ps | grep -q "chatbot-app"; then
        echo "✅ Application deployed successfully!"
        echo "🌐 Access your application at: http://localhost:5000"
        echo "📊 View logs with: docker logs -f chatbot-app"
        echo "⏹️  Stop with: docker stop chatbot-app"
    else
        echo "❌ Deployment failed. Checking logs..."
        docker logs chatbot-app
        exit 1
    fi
}

# Main menu
echo ""
echo "Choose deployment method:"
echo "1) Docker Compose (Recommended)"
echo "2) Direct Docker"
echo "3) Check deployment status"
echo "4) Stop deployment"
echo "5) View logs"
echo ""

read -p "Enter your choice (1-5): " choice

case $choice in
    1)
        check_env_file
        deploy_with_compose
        ;;
    2)
        check_env_file
        deploy_with_docker
        ;;
    3)
        echo "🔍 Checking deployment status..."
        if docker-compose ps 2>/dev/null | grep -q "Up"; then
            echo "✅ Docker Compose deployment is running"
            docker-compose ps
        elif docker ps | grep -q "chatbot-app"; then
            echo "✅ Direct Docker deployment is running"
            docker ps | grep chatbot-app
        else
            echo "❌ No running deployment found"
        fi
        ;;
    4)
        echo "⏹️  Stopping deployments..."
        docker-compose down 2>/dev/null || true
        docker stop chatbot-app 2>/dev/null || true
        docker rm chatbot-app 2>/dev/null || true
        echo "✅ All deployments stopped"
        ;;
    5)
        echo "📊 Viewing logs..."
        if docker-compose ps 2>/dev/null | grep -q "Up"; then
            docker-compose logs -f
        elif docker ps | grep -q "chatbot-app"; then
            docker logs -f chatbot-app
        else
            echo "❌ No running deployment found"
        fi
        ;;
    *)
        echo "❌ Invalid choice. Exiting."
        exit 1
        ;;
esac