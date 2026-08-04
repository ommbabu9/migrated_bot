 # option_bot/config/daily_limits.py
# Jai Jagannath 🙏

MAX_TRADES_MORNING = 1
MAX_TRADES_AFTERNOON = 1

MAX_DAILY_LOSS = -10
MAX_DAILY_PROFIT = 20

def can_trade(stats):
    """
    stats = {
        'morning_trades': int,
        'afternoon_trades': int,
        'daily_pnl': float
    }
    """
    if stats['daily_pnl'] <= MAX_DAILY_LOSS:
        return False

    if stats['daily_pnl'] >= MAX_DAILY_PROFIT:
        return False

    if stats['morning_trades'] > MAX_TRADES_MORNING:
        return False

    if stats['afternoon_trades'] > MAX_TRADES_AFTERNOON:
        return False

    return True
