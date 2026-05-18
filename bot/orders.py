from bot.client import BinanceFuturesClient

class OrderManager:
    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None) -> dict:
        endpoint = "/fapi/v1/order"
        
        payload = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity,
        }
        
        if order_type.upper() == "LIMIT":
            if not price:
                return {"success": False, "error": "Price is required for LIMIT orders."}
            payload["price"] = price
            payload["timeInForce"] = "GTC"  # Good 'Til Cancelled (Required for standard Limit orders)

        return self.client.send_signed_request("POST", endpoint, payload)