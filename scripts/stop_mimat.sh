#!/bin/bash
# خاموش کردن MimAT

SESSION="mimat"

if tmux has-session -t $SESSION 2>/dev/null; then
    tmux kill-session -t $SESSION
    echo "�� MimAT خاموش شد."
else
    echo "⚠️ MimAT در حال اجرا نیست."
fi
