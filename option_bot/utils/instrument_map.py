from option_bot.token_manager import get_kite

_symbol_token = None

def get_symbol_token_map():
    global _symbol_token

    if _symbol_token is None:
        kite = get_kite()
        _symbol_token = {}

        for ins in kite.instruments("NFO"):
            _symbol_token["NFO:" + ins["tradingsymbol"]] = ins["instrument_token"]

    return _symbol_token
