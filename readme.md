# RAG Chatbot - NEC & Wattmonk Assistant

A Retrieval-Augmented Generation (RAG) based chatbot application that provides intelligent responses from multiple knowledge sources. The system handles general conversational queries, provides specific information from NEC (National Electrical Code) guidelines, and answers company-specific questions about Wattmonk services.

## Features

- ⚡ **Multi-Source Intelligence**: Seamlessly switches between NEC codes, Wattmonk services, and general knowledge
- 🤖 **Advanced RAG Pipeline**: Combines document retrieval with AI generation for accurate responses
- 📊 **Intent Classification**: Automatically routes queries to appropriate knowledge sources
- 💬 **Conversational Memory**: Maintains context across multiple exchanges
- 📁 **Document Upload**: Support for adding additional PDF and text documents
- 🔍 **Source Attribution**: Clear indication of information sources and confidence levels

## Quick Start

### Prerequisites

- Python 3.11 or higher
- Google Gemini API key ([Get one here](https://ai.google.dev/))

### Installation

```bash
# Clone the repository
git clone https://github.com/kkhr13/ai-chatbot.git
cd ai-chatbot

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### Running the Application

```bash
# IMPORTANT: Activate the virtual environment first
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Set your API key (if not in .env file)
export GEMINI_API_KEY="your_actual_api_key_here"

# Run the application
streamlit run app.py --server.port 5000
```

The application will be available at `http://localhost:5000` (or the next available port like 5001, 5002, etc. if 5000 is busy).

**🚨 Important:** Always activate the virtual environment before running the application, otherwise you'll get import errors!

## Platform-Specific Setup Instructions

### 🍎 macOS Setup

#### Prerequisites:
```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python 3.11+ using Homebrew
brew install python@3.11

# Verify installation
python3 --version  # Should be 3.11+
```

#### Setup:
```bash
# Clone and navigate to project
git clone https://github.com/kkhr13/ai-chatbot.git
cd ai-chatbot

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env file and add your GEMINI_API_KEY

# Run application
./start.sh
```

### 🐧 Linux (Ubuntu/Debian) Setup

#### Prerequisites:
```bash
# Update package list
sudo apt update

# Install Python 3.11+ and pip
sudo apt install python3.11 python3.11-venv python3-pip

# Install git if not already installed
sudo apt install git

# Verify installation
python3.11 --version
```

#### Setup:
```bash
# Clone and navigate to project
git clone https://github.com/kkhr13/ai-chatbot.git
cd ai-chatbot

# Create and activate virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env file: nano .env (add GEMINI_API_KEY=your_key_here)

# Make start script executable
chmod +x start.sh

# Run application
./start.sh
```

### 🪟 Windows Setup

#### Prerequisites:
```powershell
# Install Python 3.11+ from Microsoft Store or python.org
# Verify installation
python --version  # Should be 3.11+

# Install Git for Windows if not already installed
# Download from: https://git-scm.com/download/win
```

#### Setup (PowerShell):
```powershell
# Clone and navigate to project
git clone https://github.com/kkhr13/ai-chatbot.git
cd ai-chatbot

# Create and activate virtual environment
python -m venv venv
venv\Scripts\Activate.ps1

# If execution policy error, run:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install dependencies
pip install -r requirements.txt

# Set up environment
copy .env.example .env
# Edit .env file in notepad and add your GEMINI_API_KEY

# Run application
python -m streamlit run app.py --server.port 5000
```

#### Setup (Command Prompt):
```cmd
# Clone and navigate to project
git clone https://github.com/kkhr13/ai-chatbot.git
cd ai-chatbot

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate.bat

# Install dependencies
pip install -r requirements.txt

# Set up environment
copy .env.example .env
# Edit .env file and add your GEMINI_API_KEY

# Run application
streamlit run app.py --server.port 5000
```

### 🐍 Python Environment Managers

#### Using Conda:
```bash
# Create conda environment
conda create -n ai-chatbot python=3.11
conda activate ai-chatbot

# Install pip in conda environment
conda install pip

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run app.py --server.port 5000
```

#### Using PyEnv (macOS/Linux):
```bash
# Install specific Python version
pyenv install 3.11.5
pyenv local 3.11.5

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Continue with normal setup...
pip install -r requirements.txt
```

## Docker Deployment 🐳

Deploy the application using Docker for consistent behavior across all platforms:

### Prerequisites:
- [Docker](https://docs.docker.com/get-docker/) installed on your system
- [Docker Compose](https://docs.docker.com/compose/install/) (usually included with Docker Desktop)

### Option 1: Docker Compose (Recommended)

**Step 1: Set up environment**
```bash
# Clone the repository
git clone https://github.com/kkhr13/ai-chatbot.git
cd ai-chatbot

# Create environment file
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

**Step 2: Deploy with Docker Compose**
```bash
# Build and start the application
docker-compose up --build

# Or run in background
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop the application
docker-compose down
```

### Option 2: Direct Docker Commands

**Build and run manually:**
```bash
### Quick Docker Setup:
```bash
# Build the Docker image
docker build -t ai-chatbot .

# Run the container with API key
docker run -d \
  --name chatbot-app \
  -p 5000:5000 \
  -e GEMINI_API_KEY=your_actual_api_key_here \
  ai-chatbot
# View logs
docker logs -f chatbot-app

# Stop and remove container
docker stop chatbot-app
docker rm chatbot-app
```

### Option 3: Production Deployment

**With external volumes and restart policy:**
```bash
# Create a named volume for persistent data
docker volume create chatbot-data

# Run with production settings
docker run -d \
  --name chatbot-production \
  --restart unless-stopped \
  -p 5000:5000 \
  -e GEMINI_API_KEY=your_actual_api_key_here \
  -v chatbot-data:/app/uploads \
  -v $(pwd)/knowledge_base:/app/knowledge_base:ro \
  ai-chatbot
```

### Docker Deployment Features:

✅ **Multi-stage build** for optimized image size  
✅ **Non-root user** for enhanced security  
✅ **Health checks** for monitoring  
✅ **Volume mounts** for persistent data  
✅ **Environment variable** configuration  
✅ **Auto-restart** on failure  

### Accessing the Application:

Once deployed, access the application at:
- **Local**: http://localhost:5000
- **Server**: http://your-server-ip:5000

### Docker Troubleshooting:

**Check container status:**
```bash
docker ps -a
```

**View container logs:**
```bash
docker logs chatbot-app
# or for compose
docker-compose logs chatbot
```

**Execute commands in container:**
```bash
docker exec -it chatbot-app /bin/bash
```

**Rebuild after code changes:**
```bash
docker-compose down
docker-compose up --build
```

## Cloud Deployment Options ☁️

### Deploy to Railway

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/template/ai-chatbot)

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

### Deploy to Render

1. Fork this repository
2. Connect your GitHub account to [Render](https://render.com)
3. Create a new Web Service
4. Set environment variables:
   - `GEMINI_API_KEY=your_api_key_here`
5. Deploy!

### Deploy to Heroku

```bash
# Install Heroku CLI and login
heroku login

# Create Heroku app
heroku create your-chatbot-app

# Set environment variables
heroku config:set GEMINI_API_KEY=your_api_key_here

# Deploy
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

### Deploy to Google Cloud Run

```bash
# Build and push to Google Container Registry
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/ai-chatbot

# Deploy to Cloud Run
gcloud run deploy ai-chatbot \
  --image gcr.io/YOUR_PROJECT_ID/ai-chatbot \
  --platform managed \
  --region us-central1 \
  --set-env-vars GEMINI_API_KEY=your_api_key_here \
  --allow-unauthenticated
```

### Deploy to AWS ECS

1. Create ECR repository
2. Build and push Docker image to ECR
3. Create ECS task definition
4. Deploy using ECS service

### Environment Variables for Cloud Deployment:

| Variable | Description | Required |
|----------|-------------|----------|
| `GEMINI_API_KEY` | Google Gemini API key | ✅ Yes |
| `STREAMLIT_SERVER_PORT` | Port number (default: 5000) | ❌ No |
| `STREAMLIT_SERVER_HEADLESS` | Run in headless mode | ❌ No |

## Detailed Setup Instructions

### Step 2: Install Dependencies

```bash
# Upgrade pip to latest version
python -m pip install --upgrade pip

# Install all required packages
pip install -r requirements.txt

# Verify key packages are installed
pip list | grep -E "(streamlit|google-genai|PyPDF2|faiss-cpu)"
```

### Step 3: API Key Configuration

1. **Get Google Gemini API Key:**
   - Go to [Google AI Studio](https://ai.google.dev/)
   - Sign in with your Google account
   - Create a new API key
   - Copy the API key

2. **Set up environment variables:**
   ```bash
   # Copy the example environment file
   cp .env.example .env
   
   # Edit the .env file and add your API key
   echo "GEMINI_API_KEY=your_actual_api_key_here" > .env
   ```

   **Alternative: Set environment variable directly**
   ```bash
   # For current session only
   export GEMINI_API_KEY="your_actual_api_key_here"
   ```

### Step 4: Verify Installation

```bash
# CRITICAL: Activate virtual environment first
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Verify you're in the correct Python environment
which python  # Should show path with /venv/bin/python

# Test Python imports
python -c "import streamlit, PyPDF2, faiss, numpy; from google import genai; print('All imports successful!')"

# Test API key (optional)
python -c "import os; print('API Key set:', bool(os.getenv('GEMINI_API_KEY')))"
```

### Step 5: Run the Application

```bash
# CRITICAL: Ensure virtual environment is still activated
source venv/bin/activate  # If not already activated

# Set API key if not in .env file
export GEMINI_API_KEY="your_actual_api_key_here"

# Start the Streamlit application
streamlit run app.py --server.port 5000

# If port 5000 is busy, try another port
streamlit run app.py --server.port 5001
# or 5002, 5003, etc.
```

**🎉 Success!** Your application should now be running at `http://localhost:5000` (or whichever port you used)

#### Alternative: Use the Startup Script (Recommended)

For easier startup, use the provided script:

```bash
# Make the script executable (one time only)
chmod +x start.sh

# Run the application
./start.sh
```

This script will:
- ✅ Automatically activate the virtual environment
- ✅ Find an available port
- ✅ Check for common issues
- ✅ Start the application with proper configuration

## Usage Guide

### First Time Setup

1. **Initialize the System:**
   - Open the application in your browser
   - Enter your Gemini API key in the sidebar (if not set in .env)
   - Click "Initialize System" to process the knowledge base documents

2. **Start Chatting:**
   - Ask questions about NEC electrical codes
   - Inquire about Wattmonk services
   - Have general conversations about electrical engineering

### Example Queries

**NEC Questions:**
- "What are the grounding requirements for electrical panels?"
- "Explain NEC 250.4 requirements"
- "What is the minimum wire gauge for 20 amp circuits?"

**Wattmonk Questions:**
- "What services does Wattmonk offer?"
- "How fast is the permit plan turnaround?"
- "What is the Zippy tool?"

**General Questions:**
- "How do solar panels work?"
- "What is the difference between AC and DC?"
- "Explain electrical safety best practices"

## Troubleshooting

### Common Issues

1. **ImportError: cannot import name 'genai' from 'google'**
   ```bash
   # This is the MOST COMMON issue - you're not in the virtual environment!
   # Always activate the virtual environment first:
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Verify you're in the correct environment:
   which python  # Should show path with /venv/bin/python
   ```

2. **ModuleNotFoundError: No module named 'PyPDF2'**
   ```bash
   # Ensure you're in the virtual environment
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install --upgrade PyPDF2
   ```

3. **Port already in use error**
   ```bash
   # Try a different port
   streamlit run app.py --server.port 5001
   # or 5002, 5003, etc.
   ```

4. **API Key errors**
   ```bash
   # Verify your API key is set
   echo $GEMINI_API_KEY
   
   # If empty, set it again
   export GEMINI_API_KEY="your_actual_api_key_here"
   ```

5. **Package installation errors in virtual environment**
   ```bash
   # Use explicit pip installation without --user flag
   python -m pip install --no-user -r requirements.txt
   ```

### Performance Tips

- The first initialization may take a few minutes to process documents
- Responses are typically faster after the initial document processing
- For better performance, ensure stable internet connection for API calls

## Project Structure

```
ai-chatbot/
├── app.py                    # Main Streamlit application
├── document_processor.py     # PDF/text processing utilities
├── vector_store.py          # FAISS vector storage implementation
├── rag_pipeline.py          # Main RAG logic and response generation
├── intent_classifier.py     # Query intent classification
├── utils.py                 # Helper utilities
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
├── .gitignore              # Git ignore rules
├── knowledge_base/         # Document storage
│   ├── nec_code.pdf        # NEC documentation
│   └── wattmonk_info.txt   # Wattmonk company information
└── .streamlit/
    └── config.toml         # Streamlit configuration
```

# Technical Documentation

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit for rapid web application development
- **Session Management**: Streamlit's session state for maintaining conversation history and system initialization
- **UI Pattern**: Wide layout with expandable sidebar for optimal user experience
- **State Management**: Persistent storage of messages, RAG pipeline, vector store, and document processing status

## Backend Architecture
- **AI Provider**: Google Gemini API for both text generation and embeddings
- **RAG Pipeline**: Custom implementation with three main components:
  - Document processor for PDF and text file handling
  - Vector store using FAISS for similarity search
  - Intent classifier for query routing
- **Document Processing**: PyPDF2 for PDF extraction with token-based chunking using tiktoken
- **Embedding Strategy**: Gemini's text-embedding-004 model with 768-dimensional vectors

## Data Storage Solutions
- **Vector Database**: FAISS (Facebook AI Similarity Search) with inner product indexing for cosine similarity
- **Document Storage**: In-memory storage of processed document chunks with metadata
- **Knowledge Base**: File-based storage with two primary sources:
  - NEC Code (PDF format)
  - Wattmonk company information (text format)

## Intent Classification System
- **Hybrid Approach**: Combines keyword-based scoring with LLM classification
- **Query Routing**: Directs queries to appropriate knowledge sources (NEC, Wattmonk, or general)
- **Fallback Mechanism**: Uses Gemini for intent classification when keyword scores are insufficient
- **Source Filtering**: Applies search filters based on classified intent

## Authentication and Authorization
- **API Security**: Environment variable-based API key management for Gemini
- **No User Authentication**: Public-facing application without user login requirements

# External Dependencies

## AI Services
- **Google Gemini API**: Primary AI provider for text generation and embeddings
  - Models: Gemini Pro for chat responses, text-embedding-004 for document embeddings
  - Authentication: API key-based access via GEMINI_API_KEY environment variable

## Python Libraries
- **streamlit**: Web application framework
- **PyPDF2**: PDF text extraction
- **tiktoken**: Token counting and text chunking
- **numpy**: Numerical operations for embeddings
- **faiss-cpu**: Vector similarity search
- **google-genai**: Official Google Generative AI client library

## Document Sources
- **NEC Code**: National Electrical Code documentation in PDF format
- **Wattmonk Information**: Company-specific documentation in text format

## Development Tools
- **Environment Management**: Python environment with pip-based dependency management
- **Configuration**: Environment variables for API key management
- **Error Handling**: Comprehensive exception handling across all components

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support, please open an issue on GitHub or contact the development team.

---

**Built with ❤️ using Python, Streamlit, and Google Gemini AI**