# Hogwarts House Cup Leaderboard

A real-time leaderboard system for tracking Hogwarts house points with a FastAPI backend and React frontend.

## Features

- Real-time house points ingestion and storage
- SQLite database for local data persistence
- REST API with time-windowed queries (5 minutes, 1 hour, all time)
- WebSocket support for live updates
- React frontend with real-time leaderboard
- Production-grade error handling and logging

## Project Structure

```
hogwarts-leaderboard/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   └── websocket.py
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── App.js
│   │   └── index.js
│   ├── package.json
│   └── package-lock.json
├── data_gen.py
└── README.md
```

## Setup and Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the backend server:
```bash
python run.py
```

The backend will start on `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The frontend will start on `http://localhost:3000`

### Data Generator

To start generating house points data, you have two options:

**Option 1: Direct data generation (prints to console)**
```bash
python data_gen.py
```

**Option 2: Send data to API (recommended)**
```bash
pip install -r requirements.txt
python data_client.py
```

The data client will send events to the running backend API and you'll see real-time updates in the frontend.

## API Endpoints

- `GET /api/leaderboard?window={5m|1h|all}` - Get house totals for time window
- `POST /api/events` - Submit house points event
- `WS /ws` - WebSocket connection for live updates

## Usage

1. **Start the backend server**
   ```bash
   cd backend
   python run.py
   ```

2. **Start the frontend application** (in a new terminal)
   ```bash
   cd frontend
   npm start
   ```

3. **Run the data client** (in a new terminal)
   ```bash
   python data_client.py
   ```

4. **Open your browser** to `http://localhost:3000`

5. **Use the interface**:
   - Use time window buttons (5 Minutes, 1 Hour, All Time) to filter results
   - Toggle "Stop Updates"/"Start Updates" to control live updates
   - Watch the leaderboard update in real-time as new house points are awarded

## Quick Start

For the fastest setup, run these commands in separate terminals:

```bash
# Terminal 1 - Backend
cd backend && python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt && python run.py

# Terminal 2 - Frontend  
cd frontend && npm install && npm start

# Terminal 3 - Data Generator
pip install -r requirements.txt && python data_client.py
```

## Testing

To verify the API is working correctly:

```bash
pip install -r requirements.txt
python test_api.py
```

This will create some test events and verify all endpoints are functioning.

## Technologies Used

- **Backend**: FastAPI, SQLite, WebSockets, Pydantic
- **Frontend**: React, WebSocket client, CSS Grid
- **Database**: SQLite with proper indexing
- **Real-time**: WebSocket connections for live updates