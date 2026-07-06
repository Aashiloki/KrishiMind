# KrishiMind: Agricultural Multi-Agent System

KrishiMind is a next-generation agricultural intelligence platform built for the Kaggle Hackathon using the **Google AI Agents Development Kit (ADK)** and the **Model Context Protocol (MCP)**. 

It empowers farmers with precise, context-aware advice by orchestrating specialized AI agents.

## Architecture Overview

```mermaid
graph TD
    A["👨‍🌾 Farmer / User\n(React Frontend)"] -->|HTTP POST /query| B

    subgraph "FastAPI Backend"
        B["🔀 API Entry Point\n(main.py)"]
        B --> C

        subgraph "Google ADK Multi-Agent System"
            C["🧠 Orchestrator Agent\n(gemini-2.5-pro)\n• Analyzes intent\n• Routes to sub-agents\n• Calls MCP tools"]
            C -->|"Soil data query"| D["🌱 Agronomist Agent\n(gemini-2.5-flash)\n• calculate_npk_ratio()"]
            C -->|"Hindi translation"| E["🗣️ Translator Agent\n(gemini-2.5-flash)\n• Localizes output"]
            D -->|"Precise NPK values"| C
            E -->|"Hindi response"| C
        end

        subgraph "MCP Data Layer"
            C <-->|"MCP Client call"| F["📡 MCP Server\n(mcp_server/server.py)"]
            F --> G["☁️ get_weather()\nMock real-time\nIndian weather data"]
            F --> H["💰 get_mandi_prices()\nMock real-time\nMandi market rates"]
        end
    end

    C -->|"Final Hindi advice"| A
```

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
├── .env.example              # ⬅️ Copy this to .env and add your API key
└── README.md                 # This documentation
```

## Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+
- A Google Gemini API key ([get one free here](https://aistudio.google.com/app/apikey))

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/KrishiMind.git
cd KrishiMind
```

### 2. Configure Environment Variables
```bash
# Copy the template and fill in your Gemini API key
cp .env.example .env
# Edit .env and set: GEMINI_API_KEY=your_key_here
```

### 3. Backend Setup
```bash
# Create and activate a virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
cd backend
pip install -r requirements.txt
```

### 4. Start the Backend API
The FastAPI server will automatically handle spinning up the ADK Orchestrator and connecting to the MCP Server.
```bash
uvicorn main:app --reload --port 8000
```

### 5. Frontend Setup
In a **new terminal window**, start the React Vite frontend:
```bash
cd frontend
npm install
npm run dev
```

The application will be available at **`http://localhost:5173`**.

## Core Technologies

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React + Vite | Premium glassmorphism chat dashboard |
| Backend | FastAPI (Python) | REST API & agent orchestration |
| Orchestration | Google ADK | Multi-agent coordination |
| Data Layer | MCP (Model Context Protocol) | Real-time weather & market data |
| LLM (Reasoning) | Gemini 2.5 Pro | Orchestrator — complex planning |
| LLM (Execution) | Gemini 2.5 Flash | Sub-agents — fast, targeted tasks |

## UI Design
The frontend is built with React and Vite, featuring a premium glassmorphism design with an earthy color palette (greens and browns) reflecting the agricultural theme. It includes micro-animations, live agent trace logs, and a responsive layout.

## Security
- ✅ Zero API keys or secrets in the codebase
- ✅ `.env` is listed in `.gitignore`
- ✅ `.env.example` template provided for easy onboarding
- ✅ All sensitive config loaded via `python-dotenv` and `os.getenv()`
