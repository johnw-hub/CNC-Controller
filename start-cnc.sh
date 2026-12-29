#!/bin/bash

set -e

if tmux has-session -t cnc 2>/dev/null; then
    exec tmux attach -t cnc
fi

SIM="$HOME/cncjs-source/grbl-simulator"

# GRBL simulator
tmux new-session -d -s cnc -n GRBL -c "$SIM" \
    'node grbl-server.js 8888; exec bash'

sleep 2

# Virtual serial bridge
tmux new-window -t cnc -n Serial -c "$SIM" \
    'node serial-bridge.js 8888 /tmp/ttyGRBL; exec bash'

# Wait for virtual serial port
for i in {1..20}; do
    [ -c /tmp/ttyGRBL ] && break
    sleep 1
done

if [ ! -c /tmp/ttyGRBL ]; then
    echo "Virtual serial port failed to start."
    exit 1
fi

# CNCjs
tmux new-window -t cnc -n CNCjs \
    'cncjs --config ~/.cncrc; exec bash'

# Resource monitoring
tmux new-window -t cnc -n Monitor 'htop'

# Local graphical interface
if ! sudo systemctl is-active --quiet cnc-display-test; then
    sudo systemd-run \
        --unit=cnc-display-test \
        -p User=john \
        -p PAMName=login \
        -p TTYPath=/dev/tty8 \
        -p StandardInput=tty \
        /usr/bin/startx \
        /usr/bin/python3 /home/john/cnc-display-test.py \
        -- :0 vt8 -keeptty -nolisten tcp
fi

# Attach to terminal session
tmux attach -t cnc
