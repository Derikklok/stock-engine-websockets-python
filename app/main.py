from fastapi import FastAPI,WebSocket, WebSocketDisconnect
import asyncio

from app.websocket_manager import ConnectionManager
from app.stock_engine import StockEngine

app =  FastAPI()

manager = ConnectionManager()
engine = StockEngine()

async def market_broadcaster():
    while True:
        await asyncio.sleep(2)

        for symbol in engine.stocks:
            engine.stocks[symbol] += 1

        await manager.broadcast({
            "type": "market_update",
            "stocks": engine.stocks
        })

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(engine.simulate_market())
    asyncio.create_task(market_broadcaster())
    
@app.websocket("/ws/stocks")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)