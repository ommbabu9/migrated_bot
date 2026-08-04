#!/bin/bash

cd ~/files

LOG_FILE="option_bot/logs/paper_live.log"

echo "🚀 Smart Bot Started..."

start_bot() {
    pkill -9 -f option_bot.main
    sleep 2
    nohup python3 -u -m option_bot.main > $LOG_FILE 2>&1 &
    echo "✅ Bot restarted at $(date)"
}

start_bot

while true
do
    sleep 30

    CURRENT_TIME=$(date +"%H:%M")

    # 🟢 market time check (09:15–15:30)
    if [[ "$CURRENT_TIME" < "09:15" || "$CURRENT_TIME" > "15:30" ]]; then
        echo "⏸ Market Closed ($CURRENT_TIME) → No Check"
        continue
    fi

    LAST_LINES=$(tail -n 20 $LOG_FILE)

    COUNT=$(echo "$LAST_LINES" | grep -c "\[PRICE\]")
    UNIQUE=$(echo "$LAST_LINES" | grep "\[PRICE\]" | awk '{print $NF}' | sort | uniq | wc -l)

    echo "📊 Price count=$COUNT unique=$UNIQUE"

    if [ "$COUNT" -lt 5 ] || [ "$UNIQUE" -le 1 ]; then
        echo "🚨 DATA STUCK → RESTARTING BOT"
        start_bot
    fi

done
