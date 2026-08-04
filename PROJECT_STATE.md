# OPTION BOT – PROJECT STATE (SINGLE SOURCE OF TRUTH)
# Jai Jagannath 🙏

----------------------------------------------------------------
## 1. PURPOSE (WHY THIS BOT EXISTS)
----------------------------------------------------------------
- Objective: ❝सब दिन नहीं, सिर्फ सही दिन ट्रेड❞
- Philosophy: Capital protection > Frequency > Profit
- Mode: PAPER (Live-like execution, zero real money risk)

----------------------------------------------------------------
## 2. CONFIRMED EDGE (FINAL – DO NOT DILUTE)
----------------------------------------------------------------
EDGE NAME        : FAILED MOVE – MORNING
STATUS           : CONFIRMED (Backtest + Robustness done)

TIME WINDOW      : 09:45 – 10:00 IST  
INSTRUMENT       : NIFTY (Index logic, options execution later)

SETUP LOGIC
- Opening structure forms
- Breakout happens
- Price FAILS to sustain
- Price returns back inside range
- Single reversal trade only

RANGE FILTER
- Opening Range (OR): 65 – 130 points ONLY
- Below 65  → Skip (noise)
- Above 130 → Skip (trend risk)

RISK / REWARD
- Target : +10 points
- Stop   : -10 points
- RR     : 1 : 1 (intentional, stability > greed)

FREQUENCY EXPECTATION
- ~1 trade in 8–12 trading days
- Missing trades = SUCCESS, not failure

----------------------------------------------------------------
## 3. BACKTEST PROOF (IMMUTABLE)
----------------------------------------------------------------
TEST TYPE        : STRICT + FILTERED
PERIOD COVERED  : Jul 2025 – Jan 2026

RESULTS
- Trade Days     : 45
- Total PNL      : +450 points
- Avg / Trade    : +10 points
- Max Drawdown   : 0
- Losing Streak  : NONE
- Nature         : Selective, sparse, high quality

----------------------------------------------------------------
## 4. SECONDARY EDGE (OPTIONAL / PAPER ONLY)
----------------------------------------------------------------
EDGE NAME        : AFTERNOON FAILED CONTINUATION
STATUS           : PAPER OBSERVATION ONLY

TIME WINDOW      : 13:30 – 14:30
TARGET / SL      : +10 / -10
RULE             : Only if MORNING edge did NOT trigger

NOTE
- This edge is NOT yet promoted to live
- Treated as research / bonus only

----------------------------------------------------------------
## 5. HARD RISK RULES (NON-NEGOTIABLE)
----------------------------------------------------------------
- Max trades per DAY        : 1
- Max loss per DAY         : -10 points
- Cooldown after SL        : Enabled (mandatory)
- No revenge trades        : Ever
- No force trades          : If no setup → NO TRADE

RULE VIOLATION = BOT MUST STOP

----------------------------------------------------------------
## 6. LIVE EXECUTION STATUS
----------------------------------------------------------------
Broker          : Zerodha (Kite Connect)
Mode            : PAPER
Token Check     : On startup
Data Source     : Live market feed (1m candles)

CURRENT STATE
- Bot starts only during market hours
- No trade today if setup absent
- Discipline > Activity

----------------------------------------------------------------
## 7. LOGS & AUDIT TRAIL
----------------------------------------------------------------
PRIMARY LOGS
- option_bot/logs/paper_trade.log
- option_bot/logs/trade_log.jsonl

DAILY OBSERVATION LOG
- option_bot/logs/daily_paper_YYYY-MM-DD.log

Logs are LAW.  
If log ≠ memory → log wins.

----------------------------------------------------------------
## 8. RESTART / CONTROL COMMANDS
----------------------------------------------------------------
STOP BOT
pkill -f option_bot.main

START BOT (PAPER)
nohup python3 -u -m option_bot.main > bot_live.log 2>&1 &

----------------------------------------------------------------
## 9. CHANGE MANAGEMENT RULE
----------------------------------------------------------------
- If logic changes → UPDATE THIS FILE FIRST
- Code must follow this file
- Backtest results must reference this file version

This file defines current reality.
----------------------------------------------------------------
