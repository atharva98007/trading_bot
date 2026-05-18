def validate_inputs(symbol: str, side: str, order_type: str, quantity: str, price: str = None) -> tuple:
    """
    Validates formatting and converts data types. 
    Returns (is_valid, error_message, validated_data_dict)
    """
    if not symbol.isalnum():
        return False, "Symbol must be alphanumeric (e.g., BTCUSDT).", {}
        
    if side.upper() not in ["BUY", "SELL"]:
        return False, "Side must be either BUY or SELL.", {}
        
    if order_type.upper() not in ["MARKET", "LIMIT"]:
        return False, "Order type must be either MARKET or LIMIT.", {}
        
    try:
        qty_float = float(quantity)
        if qty_float <= 0:
            return False, "Quantity must be greater than zero.", {}
    except ValueError:
        return False, "Quantity must be a valid number.", {}
        
    price_float = None
    if order_type.upper() == "LIMIT":
        if not price:
            return False, "Price is mandatory for LIMIT orders.", {}
        try:
            price_float = float(price)
            if price_float <= 0:
                return False, "Price must be greater than zero.", {}
        except ValueError:
            return False, "Price must be a valid number.", {}

    return True, "", {
        "symbol": symbol.upper(),
        "side": side.upper(),
        "order_type": order_type.upper(),
        "quantity": qty_float,
        "price": price_float
    }