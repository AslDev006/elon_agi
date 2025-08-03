# E'lon AGI Bot - Replit Tashqarida Ishlatish

## 🚀 Tez Ishga Tushirish

### 1. Fayllarni yuklab oling:
```bash
# Deployment package
wget https://github.com/your-repo/elon-agi-bot/releases/download/v1.0/elon_agi_deployment.tar.gz
tar -xzf elon_agi_deployment.tar.gz
cd elon_agi_bot
```

### 2. Avtomatik o'rnatish:
```bash
python run_production.py
```

Bu script:
- ✅ Kerakli kutubxonalarni o'rnatadi
- ✅ .env fayl yaratadi  
- ✅ Tokenlarni so'raydi
- ✅ Bot ishga tushiradi

## 📋 Manual O'rnatish

### 1. Python kutubxonalar:
```bash
pip install pytelegrambotapi requests python-dotenv supabase
```

### 2. .env fayl yarating:
```env
BOT_TOKEN=your_bot_token_here
CHANNEL_ID=-1002607568935
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

### 3. Bot ishga tushiring:
```bash
python production_bot.py
```

## 🔧 Server Setup

### Ubuntu/Debian:
```bash
# Dependencies
sudo apt update
sudo apt install python3 python3-pip

# Bot files
git clone your-repo
cd elon-agi-bot

# Virtual environment (tavsiya etiladi)
python3 -m venv venv
source venv/bin/activate

# Install
pip install -r requirements.txt

# Run
python production_bot.py
```

### Docker:
```bash
docker build -t elon-agi-bot .
docker run -d --env-file .env elon-agi-bot
```

### Systemd Service:
```bash
sudo cp elon-agi-bot.service /etc/systemd/system/
sudo systemctl enable elon-agi-bot
sudo systemctl start elon-agi-bot
```

## ✅ Xususiyatlar

- **🧠 AGI Powered**: Aqlli matn tahlili va tahrirlash
- **📷 Rasm Support**: 2 tagacha rasm yuklash
- **🔒 Security**: Spam va xavfli kontent filtri
- **📊 Categories**: 10+ kategoriya avtomatik aniqlash
- **💬 Interactive**: Etishmayotgan ma'lumot so'rash
- **🌐 Universal**: Replit, VPS, Cloud da ishlaydi

## 🛠️ Maintenance

### Loglarni ko'rish:
```bash
tail -f production.log
```

### Qayta ishga tushirish:
```bash
sudo systemctl restart elon-agi-bot
```

### Yangilash:
```bash
git pull origin main
sudo systemctl restart elon-agi-bot
```

## 🆘 Muammolar

**Bot ishga tushmayapti?**
- Bot token to'g'ri ekanligini tekshiring
- Kanal ID to'g'ri formatda ekanligini tekshiring
- Internet aloqasini tekshiring

**AGI ishlamayapti?**
- `agi_core` papka mavjudligini tekshiring
- Python 3.8+ versiyasini tekshiring

**Kanal xatosi?**
- Bot admin huquqiga ega ekanligini tekshiring
- Kanal ID `-100` bilan boshlanishini tekshiring

## 📞 Yordam

Muammo bo'lsa: @elon_agi kanalida yozing yoki GitHub'da issue yarating.

---
**Replit tashqarida 100% ishlaydi! ✅**