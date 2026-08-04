class GlobalPositionManager:

    def __init__(self, logger):
        self.log = logger
        self.position = None

    # --------------------------------
    # CHECK POSITION
    # --------------------------------
    def has_position(self):
        return self.position is not None

    # --------------------------------
    # REGISTER ENTRY
    # --------------------------------
    def register(self, position):

        if self.position is not None:
            return False

        direction = position.get("direction")

        # backward compatibility
        price = (
            position.get("price")
            or position.get("premium")
            or position.get("entry_price")
            or position.get("entry")
        )

        symbol = position.get("symbol")
        trade_id = position.get("trade_id")

        if price is None:
            self.log("PM", "❌ INVALID PRICE")
            return False

        # 🔥 KEEP FULL POSITION MEMORY
        self.position = dict(position)

        # backward compatibility
        self.position["direction"] = direction
        self.position["entry_price"] = price
        self.position["symbol"] = symbol
        self.position["trade_id"] = trade_id

        self.log(
            "PM",
            f"🟢 ENTRY REGISTERED {symbol} @ {price}"
        )

        return True

    # --------------------------------
    # GET POSITION
    # --------------------------------
    def get_position(self):
        return self.position

    # --------------------------------
    # CLOSE POSITION
    # --------------------------------
    def close_position(self):

        if self.position:
            self.log(
                "PM",
                f"🔒 POSITION CLOSED "
                f"{self.position.get('symbol')}"
            )

        self.position = None

    # --------------------------------
    # TRACK
    # --------------------------------
    def on_price(self, price):
        return None
