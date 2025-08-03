# 🚀 E'lon AGI Bot - Deployment Instructions

## Replit Tashqarisida Ishga Tushirish

### 1. 📋 Talablar
- Python 3.8+ 
- Git
- Telegram Bot Token (@BotFather dan)
- Supabase Account (ixtiyoriy)

### 2. 📥 Projektni Yuklab Olish

```bash
# GitHub dan klonlash (agar mavjud bo'lsa)
git clone https://github.com/your-username/elon-agi-bot.git
cd elon-agi-bot

# Yoki barcha fayllarni manual ko'chirish
```

### 3. 🔧 Virtual Environment Yaratish

```bash
# Virtual environment yaratish
python -m venv venv

# Faollashtirish (Linux/Mac)
source venv/bin/activate

# Faollashtirish (Windows)
venv\Scripts\activate
```

### 4. 📦 Dependencies O'rnatish

```bash
# Kerakli kutubxonalarni o'rnatish
pip install pyTelegramBotAPI>=4.14.0
pip install supabase>=2.3.4
pip install requests>=2.31.0
pip install python-dotenv>=1.0.0

# Yoki setup.py orqali
pip install -e .
```

### 5. ⚙️ Konfiguratsiya

```bash
# .env fayl yaratish
cp .env.example .env

# .env faylini tahrirlash
nano .env
```

**.env fayl mazmuni:**
```env
BOT_TOKEN=1234567890:AABBccDDee-FfGgHhIiJjKkLlMm
CHANNEL_ID=@elon_agi
SUPABASE_URL=https://abcdefgh.supabase.co
SUPABASE_KEY=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
DEBUG=False
```

### 6. 🚀 Ishga Tushirish

```bash
# Local runner orqali
python run_local.py

# Yoki to'g'ridan-to'g'ri
python simple_bot.py
```

## 🌐 Production Deployment

### VPS/Server da Deployment

#### 1. Server Sozlash
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip python3-venv git

# CentOS/RHEL
sudo yum install python3 python3-pip git
```

#### 2. Projektni Serverga Ko'chirish
```bash
# Server ga ulanish
ssh user@your-server.com

# Projektni klonlash
git clone https://github.com/your-username/elon-agi-bot.git
cd elon-agi-bot

# Virtual environment yaratish
python3 -m venv venv
source venv/bin/activate

# Dependencies o'rnatish
pip install -r requirements.txt
```

#### 3. Systemd Service Yaratish
```bash
# Service fayl yaratish
sudo nano /etc/systemd/system/elon-agi-bot.service
```

**Service fayl mazmuni:**
```ini
[Unit]
Description=E'lon AGI Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/elon-agi-bot
Environment=PATH=/home/ubuntu/elon-agi-bot/venv/bin
ExecStart=/home/ubuntu/elon-agi-bot/venv/bin/python run_local.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

#### 4. Service ni Ishga Tushirish
```bash
# Service ni yoqish
sudo systemctl enable elon-agi-bot.service
sudo systemctl start elon-agi-bot.service

# Status tekshirish
sudo systemctl status elon-agi-bot.service

# Loglarni ko'rish
sudo journalctl -u elon-agi-bot.service -f
```

### Docker bilan Deployment

#### 1. Dockerfile Yaratish
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "run_local.py"]
```

#### 2. Docker Build va Run
```bash
# Image yaratish
docker build -t elon-agi-bot .

# Container ishga tushirish
docker run -d --name elon-agi-bot \
  --env-file .env \
  --restart unless-stopped \
  elon-agi-bot
```

## 🔒 Xavfsizlik

### 1. Firewall Sozlash
```bash
# Faqat kerakli portlarni ochish
sudo ufw allow ssh
sudo ufw enable
```

### 2. SSL Sertifikat (agar webhook kerak bo'lsa)
```bash
# Let's Encrypt bilan
sudo apt install certbot
sudo certbot certonly --standalone -d yourdomain.com
```

### 3. Backup Strategiyasi
```bash
# Database backup (agar local DB ishlatilsa)
# Konfiguratsiya fayllari backup
# Environment variables backup (maxfiy!)
```

## 📊 Monitoring

### 1. Loglarni Kuzatish
```bash
# Real-time logs
tail -f /var/log/elon-agi-bot.log

# systemd logs
sudo journalctl -u elon-agi-bot.service -f
```

### 2. Process Monitoring
```bash
# Process status
ps aux | grep python

# Memory usage
free -h

# Disk usage
df -h
```

## 🆘 Troubleshooting

### Keng Tarqalgan Muammolar

1. **Bot javob bermaydi**
   - BOT_TOKEN to'g'riligini tekshiring
   - Internet ulanishni tekshiring
   - Firewall sozlamalarini ko'ring

2. **Kanal ga yoza olmaydi**
   - CHANNEL_ID to'g'riligini tekshiring
   - Bot ni kanal admin qiling
   - Kanal nomi @ bilan boshlanishini tekshiring

3. **Database xatolari**
   - SUPABASE_URL va SUPABASE_KEY ni tekshiring
   - Internet ulanishni tekshiring
   - Supabase service holatini ko'ring

### Support

Muammo bo'lsa:
1. Loglarni tekshiring
2. .env fayl to'g'riligini tasdiqlang  
3. Dependencies versiyalarini tekshiring
4. GitHub Issues da muammo yarating

---

**Muvaffaqiyatli deployment!** 🎉

Savollar bo'lsa, documentation ni ko'rib chiqing yoki support ga murojaat qiling.