#!/bin/bash
# روشن کردن MimAT در tmux

SESSION="mimat"
cd /root/MimAT || exit 1
source venv/bin/activate

if tmux has-session -t $SESSION 2>/dev/null; then
    echo "⚠️ MimAT هم‌اکنون در حال اجراست."
else
    tmux new-session -d -s $SESSION "python bots/channel_listener.py"
    echo "✅ MimAT روشن شد."
fi
