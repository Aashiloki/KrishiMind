# KrishiMind: Agricultural Multi-Agent System

KrishiMind is a next-generation agricultural intelligence platform built for the Kaggle Hackathon using the **Google AI Agents Development Kit (ADK)** and the **Model Context Protocol (MCP)**. 

It empowers farmers with precise, context-aware advice by orchestrating specialized AI agents.

## Architecture Overview

KrishiMind utilizes a multi-agent architecture to handle complex agricultural queries, integrating real-time data and specialized mathematical tools, and delivering the final output in the user's preferred language (Hindi).

### The Multi-Agent System (Powered by Google ADK)

The backend leverages `google-adk` to create a robust hierarchy of agents:
1. **Orchestrator Agent (`gemini-2.5-pro`)**: The "manager" agent that receives the user's intent, analyzes it, and delegates tasks to the sub-agents or calls the MCP tools.
2. **Agronomist Agent (`gemini-2.5-flash`)**: A specialized agent equipped with a Python function tool (`calculate_npk_ratio`) that calculates precise NPK fertilizer requirements based on soil pH, current nutrient levels, and crop type.
3. **Translator Agent (`gemini-2.5-flash`)**: Ensures the final agricultural advice is accurately translated into Hindi with appropriate terminology for Indian farmers.

### Data Integration (Powered by MCP)

The system includes a standalone **Model Context Protocol (MCP) Server** (`mcp_server/server.py`) that acts as a secure data layer, exposing tools to:
- `get_weather`: Fetches mock real-time weather data for Indian states.
- `get_mandi_prices`: Fetches mock current Mandi (market) prices for various crops.

The Orchestrator Agent acts as an MCP Client to dynamically fetch this data when a user asks about market trends or weather conditions.

## Project Structure

```text
KrishiMind/
├── backend/                  # Python FastAPI Backend
│   ├── agents/               # Google ADK Agents
│   │   ├── agronomist.py     # NPK Calculator Agent
│   │   ├── orchestrator.py   # Manager Agent
│   │   └── translator.py     # Hindi Translation Agent
│   ├── mcp_server/           # MCP Data Server
│   │   └── server.py         # Exposes weather and Mandi prices tools
│   ├── main.py               # FastAPI entry point
│   └── requirements.txt      # Backend dependencies (including google-adk)
├── frontend/                 # React (Vite) Frontend
│   ├── src/                  # Premium Glassmorphism UI
│   │   ├── App.jsx           # Chat Interface
│   │   └── index.css         # Styling
│   └── package.json          
├── .env.example              # Environment variables template
└── README.md                 # This documentation
```

## Setup Instructions

### 1. Backend Setup
Navigate to the root directory and set up the Python environment:
```bash
# Create and activate a virtual environment
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Install dependencies
cd backend
pip install -r requirements.txt
```

### 2. Environment Variables
Copy the `.env.example` file to `.env` in the root directory and add your API keys:
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Start the Backend API
The FastAPI server will automatically handle spinning up the ADK Orchestrator and connecting to the MCP Server.
```bash
cd backend
uvicorn main:app --reload --port 8000
```

### 4. Frontend Setup
In a new terminal window, start the React Vite frontend:
```bash
cd frontend
npm install
npm run dev
```

The application will be available at `http://localhost:5173`.

## UI Design
The frontend is built with React and Vite, featuring a premium glassmorphism design with an earthy color palette (greens and browns) reflecting the agricultural theme. It includes micro-animations and a responsive layout to wow the hackathon judges!
