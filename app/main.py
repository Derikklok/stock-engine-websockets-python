import json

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

        async with engine.lock:
            stocks_copy = engine.stocks.copy()

        await manager.broadcast({
            "type": "market_update",
            "stocks": stocks_copy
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
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON format"
                })
                continue

            # Validate required fields
            if not all(key in message for key in ["action", "symbol", "price"]):
                await websocket.send_json({
                    "type": "error",
                    "message": "Missing required fields: action, symbol, price"
                })
                continue

            if message["action"] == "update_price":
                symbol = message["symbol"]
                
                # Validate price
                try:
                    new_price = float(message["price"])
                    if new_price <= 0:
                        await websocket.send_json({
                            "type": "error",
                            "message": "Price must be a positive number"
                        })
                        continue
                except (ValueError, TypeError):
                    await websocket.send_json({
                        "type": "error",
                        "message": "Price must be a valid number"
                    })
                    continue

                # Check if symbol exists
                if symbol not in engine.stocks:
                    await websocket.send_json({
                        "type": "error",
                        "message": f"Symbol '{symbol}' not found. Available: {list(engine.stocks.keys())}"
                    })
                    continue

                # Update price safely with lock
                async with engine.lock:
                    engine.stocks[symbol] = round(new_price, 2)

                    await manager.broadcast({
                        "type": "market_update",
                        "stocks": engine.stocks
                    })

                # Send confirmation
                await websocket.send_json({
                    "type": "success",
                    "message": f"Price updated for {symbol}",
                    "symbol": symbol,
                    "price": engine.stocks[symbol]
                })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        # Catch any unexpected errors
        try:
            await websocket.send_json({
                "type": "error",
                "message": f"Unexpected error: {str(e)}"
            })
        except:
            pass
        finally:
            manager.disconnect(websocket)