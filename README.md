# Stock Engine Project

## What is this project?

This is a **real-time stock market simulator** that streams live stock price updates to multiple users simultaneously. It's like watching a stock ticker that updates in real-time as market prices change.

### How does it work?

- **Stock Simulator**: The app simulates stock price changes (for AAPL, GOOG, TSLA, and AMZN)
- **Real-time Updates**: Uses WebSockets to send price updates to all connected users instantly
- **Multiple Connections**: Handles multiple users watching the stock prices at the same time

### What are WebSockets?

WebSockets are like a two-way conversation between your browser and the server. Instead of repeatedly asking "Are the prices updated yet?" (which is slow), the server immediately tells you whenever a price changes. It's like having a live phone call instead of sending text messages back and forth.

## Setup Instructions

### Initialize the project
```bash
uv init stock-engine
cd stock-engine
```

### Create virtual environment
```bash
uv venv
```

This will create a .venv in your project root

### To activate the venv in linux
```bash
source .venv/bin/activate
```

### To install dependencies
```bash
uv sync
```

This installs FastAPI, Uvicorn, and WebSocket support

### To run the server
```bash
uv run uvicorn app.main:app --reload
```

The server will start at `http://127.0.0.1:8000`

### WebSocket Endpoint

Connect to `ws://127.0.0.1:8000/ws/stocks` to receive live stock price updates. You'll receive messages like:

```json
{
  "type": "market_update",
  "stocks": {
    "AAPL": 152.45,
    "GOOG": 2805.32,
    "TSLA": 698.50,
    "AMZN": 3305.20
  }
}
```