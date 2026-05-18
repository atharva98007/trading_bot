import os
from colorama import init, Fore, Style
from bot.logging_config import setup_logging, logger
from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.validators import validate_inputs

# Initialize colorama for beautiful terminal styling
init(autoreset=True)

def get_input(prompt_text, default=None):
    prompt_suffix = f" [{default}]: " if default else ": "
    val = input(Fore.CYAN + prompt_text + prompt_suffix).strip()
    return val if val else default

def main():
    setup_logging()
    
    print(Fore.GREEN + Style.BRIGHT + "\n=== BINANCE FUTURES TESTNET TRADING BOT ===")
    
    # Load API Keys safely from environment or prompt
    api_key = os.getenv("BINANCE_API_KEY") or get_input("Enter Binance Testnet API Key")
    api_secret = os.getenv("BINANCE_API_SECRET") or get_input("Enter Binance Testnet Secret Key")
    
    if not api_key or not api_secret:
        print(Fore.RED + "Error: API Credentials are required to proceed.")
        return

    client = BinanceFuturesClient(api_key, api_secret)
    order_manager = OrderManager(client)
    
    # Interactive Prompts
    symbol = get_input("Enter Crypto Pair (e.g., BTCUSDT)", default="BTCUSDT")
    side = get_input("Enter Order Side (BUY/SELL)", default="BUY")
    order_type = get_input("Enter Order Type (MARKET/LIMIT)", default="MARKET")
    quantity = get_input("Enter Order Quantity (e.g., 0.005)")
    
    price = None
    if order_type.upper() == "LIMIT":
        price = get_input("Enter Limit Execution Price")

    # Validate Core Rules
    is_valid, err_msg, clean_data = validate_inputs(symbol, side, order_type, quantity, price)
    
    if not is_valid:
        print(Fore.RED + f"\n[Validation Failed]: {err_msg}")
        return

    print(Fore.YELLOW + "\n--- Order Request Summary ---")
    print(f"Symbol: {clean_data['symbol']} | Side: {clean_data['side']} | Type: {clean_data['order_type']} | Qty: {clean_data['quantity']} | Price: {clean_data['price']}")
    
    print(Fore.BLUE + "\nExecuting order with Testnet Exchange...")
    result = order_manager.place_order(
        symbol=clean_data['symbol'],
        side=clean_data['side'],
        order_type=clean_data['order_type'],
        quantity=clean_data['quantity'],
        price=clean_data['price']
    )

    print(Fore.YELLOW + "\n--- Order Response Details ---")
    if result["success"]:
        data = result["data"]
        print(Fore.GREEN + Style.BRIGHT + "✔ SUCCESS: Order Processed Successfully!")
        print(f"Order ID     : {data.get('orderId')}")
        print(f"Status       : {data.get('status')}")
        print(f"Executed Qty : {data.get('executedQty')}")
        print(f"Avg Price    : {data.get('avgPrice', 'N/A')} (or Execution Price: {data.get('price')})")
    else:
        print(Fore.RED + Style.BRIGHT + "✘ FAILURE: API Rejected or Network Interrupted.")
        print(Fore.RED + f"Reason: {result['error']}")

if __name__ == "__main__":
    main()