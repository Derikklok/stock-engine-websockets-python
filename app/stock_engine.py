import asyncio
import random


class StockEngine:
    def __init__(self):
        self.stocks = {
            "AAPL": 150.0,
            "GOOG": 2800.0,
            "TSLA": 700.0,
            "AMZN": 3300.0,
        }
        self.lock = asyncio.Lock()

    async def simulate_market(self):
        while True:
            await asyncio.sleep(2)

            async with self.lock:
                for symbol in self.stocks:
                    change = random.uniform(-5, 5)
                    self.stocks[symbol] += change
                    self.stocks[symbol] = round(self.stocks[symbol], 2)