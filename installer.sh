sudo tee /etc/systemd/system/atv-btforget.service > /dev/null <<'EOF'
[Unit]
Description=AndroidTV Bluetooth forget
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
User=alby
Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus
ExecStart=/opt/atv-btforget/bin/python /home/alby/projects/ATV_BTForget/ServerATV.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF