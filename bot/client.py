import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
from bot.logging_config import logger

class BinanceFuturesClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError("API Key and Secret Key must be provided.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.headers = {
            "X-MBX-APIKEY": self.api_key
        }

    def _generate_signature(self, query_string: str) -> str:
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    def send_signed_request(self, method: str, endpoint: str, payload: dict = None) -> dict:
        if payload is None:
            payload = {}
        
        # Add required Binance timestamp
        payload['timestamp'] = int(time.time() * 1000)
        query_string = urlencode(payload)
        signature = self._generate_signature(query_string)
        
        url = f"{self.BASE_URL}{endpoint}?{query_string}&signature={signature}"
        
        logger.info(f"Sending {method} request to {endpoint} with params: {payload}")
        
        try:
            if method.upper() == "POST":
                response = requests.post(url, headers=self.headers, timeout=10)
            elif method.upper() == "GET":
                response = requests.get(url, headers=self.headers, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
                
            response_json = response.json()
            
            if response.status_code != 200:
                logger.error(f"API Error Response ({response.status_code}): {response_json}")
                return {"success": False, "error": response_json.get("msg", "Unknown API error")}
                
            logger.info(f"API Success Response: {response_json}")
            return {"success": True, "data": response_json}
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network Connection Failure: {e}")
            return {"success": False, "error": f"Network error: {str(e)}"}