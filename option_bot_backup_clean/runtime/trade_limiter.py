# 🛑 GLOBAL TRADE LIMITER (FINAL SAFETY)
# Jai Jagannath 🙏

MAX_TRADES_PER_DAY = 10
MAX_DAILY_LOSS = 30
MAX_CONSECUTIVE_LOSS = 3

trade_count = 0
daily_pnl = 0
loss_streak = 0
locked = False
import datetime
last_reset_date = datetime.date.today()



# ---------------- RECORD ----------------
def record_trade(pnl):

    global trade_count, daily_pnl, loss_streak, locked

    trade_count += 1
    daily_pnl += pnl

    if pnl < 0:
        loss_streak += 1
    else:
        loss_streak = 0

    print(f"[LIMIT] Trades={trade_count} PNL={round(daily_pnl,2)} LossStreak={loss_streak}")

    # ---------------- LOCK CONDITIONS ----------------
    if trade_count >= MAX_TRADES_PER_DAY:
        locked = True
        print("🛑 TRADE LIMIT HIT")

    if daily_pnl <= -MAX_DAILY_LOSS:
        locked = True
        print("🛑 DAILY LOSS LIMIT HIT")

    if loss_streak >= MAX_CONSECUTIVE_LOSS:
        locked = True
        print("🛑 LOSS STREAK LIMIT HIT")


# ---------------- CHECK ----------------
def reset_if_new_day():
    global trade_count, daily_pnl, loss_streak, locked, last_reset_date
    today = datetime.date.today()
    if today != last_reset_date:
        trade_count = 0
        daily_pnl = 0
        loss_streak = 0
        locked = False
        last_reset_date = today
        print("🔄 DAILY RESET DONE")

def can_trade():
    reset_if_new_day()

    return not locked
