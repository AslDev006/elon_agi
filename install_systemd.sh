#!/bin/bash
# E'lon AGI Bot - Systemd Service O'rnatish

echo "🚀 E'lon AGI Bot Systemd Service o'rnatilmoqda..."

# Dependencies o'rnatish
echo "📦 Dependencies o'rnatilmoqda..."
sudo apt update
sudo apt install -y python3 python3-pip git

# Bot directory yaratish
sudo mkdir -p /opt/elon-agi-bot
sudo chown $USER:$USER /opt/elon-agi-bot

# Bot files ko'chirish
echo "📁 Bot files ko'chirilmoqda..."
cp production_bot.py /opt/elon-agi-bot/
cp -r agi_core/ /opt/elon-agi-bot/
cp -r database/ /opt/elon-agi-bot/
cp -r utils/ /opt/elon-agi-bot/
cp settings.py /opt/elon-agi-bot/ 2>/dev/null || echo "settings.py topilmadi, davom etamiz"

# Python packages o'rnatish
echo "🐍 Python packages o'rnatilmoqda..."
cd /opt/elon-agi-bot
pip3 install pytelegrambotapi requests python-dotenv supabase

# .env fayl yaratish
echo "⚙️ Environment sozlanmoqda..."
cat > /opt/elon-agi-bot/.env << EOF
BOT_TOKEN=8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ
CHANNEL_ID=-1002607568935
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
EOF

# Systemd service yaratish
echo "🔧 Systemd service yaratilmoqda..."
sudo tee /etc/systemd/system/elon-agi-bot.service > /dev/null << EOF
[Unit]
Description=E'lon AGI Bot - Uzluksiz Ishlash
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=/opt/elon-agi-bot
Environment=PYTHONUNBUFFERED=1
EnvironmentFile=/opt/elon-agi-bot/.env
ExecStart=/usr/bin/python3 production_bot.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Service yoqish
echo "▶️ Service yoqilmoqda..."
sudo systemctl daemon-reload
sudo systemctl enable elon-agi-bot
sudo systemctl start elon-agi-bot

# Status ko'rsatish
echo "📊 Service holati:"
sudo systemctl status elon-agi-bot --no-pager

echo ""
echo "✅ E'lon AGI Bot muvaffaqiyatli o'rnatildi!"
echo ""
echo "📋 Boshqaruv buyruqlari:"
echo "sudo systemctl start elon-agi-bot    # Ishga tushirish"
echo "sudo systemctl stop elon-agi-bot     # To'xtatish"
echo "sudo systemctl restart elon-agi-bot  # Qayta ishga tushirish"
echo "sudo systemctl status elon-agi-bot   # Holat ko'rish"
echo "sudo journalctl -u elon-agi-bot -f   # Loglar ko'rish"