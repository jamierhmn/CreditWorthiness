# 🤖 GPT-Enhanced Creditworthiness Analysis System

A cutting-edge financial news analysis platform that leverages GPT-4 to assess creditworthiness relevance and extract key risk parameters from financial news articles.

## 🚀 Quick Start

### Prerequisites

- **Docker & Docker Compose** (recommended)
- **OpenAI API Key** ([Get here](https://platform.openai.com/api-keys))
- **NewsAPI Key** ([Get here](https://newsapi.org/register))

### Setup

```bash
# 1. Clone and setup
git clone <your-repo-url>
cd creditworthiness-analyzer

# 2. Configure environment
cp backend/.env.example backend/.env
# Edit backend/.env with your API keys

# 3. Start everything
./setup.sh

# Or use make
make setup
```

**🎉 That's it!** Your application will be running at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📋 Features

- **GPT-4 Analysis**: Smart relevance assessment and risk scoring
- **News Scraping**: 20+ financial search queries with 95%+ relevance
- **Semantic Search**: Vector database with advanced filtering
- **Interactive Dashboard**: Real-time analytics and visualizations

## 🛠️ Commands

```bash
make setup    # Complete setup
make logs     # View logs
make clean    # Clean up
make help     # Show all commands
```

## 📊 Architecture

- **Backend**: FastAPI with GPT-4 integration
- **Frontend**: React with Tailwind CSS
- **Database**: Weaviate vector database
- **Queue**: Redis for background tasks

## 🔧 Development

```bash
# Backend development
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend development  
cd frontend
npm install
npm start
```

## 📄 License

MIT License - see LICENSE file for details.
