# 🚀 KOYEB MANUAL DEPLOYMENT - STEP BY STEP

## ❌ API Deploy Muammosi:
- `elon-agi-bot` nomi allaqachon band
- Manual GitHub orqali deploy qilishimiz kerak

## 📋 MANUAL DEPLOYMENT QADAMLARI:

### 1. 📁 GITHUB REPOSITORY YARATISH

**GitHub'ga kirish:**
```
https://github.com/new
```

**Repository settings:**
- **Name:** `elon-agi-koyeb`
- **Description:** `E'lon AGI Bot - Koyeb deployment`
- **Public** repository
- **Initialize with README** ✅

### 2. 📤 FAYLLARNI YUKLASH

**Quyidagi fayllarni GitHub'ga yuklang:**

**main.py:** (koyeb_bot.py ni ko'chiring)
**requirements.txt:**
```
pytelegrambotapi==4.14.0
requests==2.31.0
python-dotenv==1.0.0
```

**Procfile:**
```
web: python main.py
```

**runtime.txt:**
```
python-3.11.0
```

### 3. 🌐 KOYEB'DA DEPLOYMENT

**Koyeb'ga kirish:**
```
https://app.koyeb.com
```

**Deployment qadamlari:**

1. **Create App** tugmasini bosing
2. **GitHub** ni tanlang
3. **Connect GitHub** qiling
4. **Repository** tanlang: `your-username/elon-agi-koyeb`
5. **App Name:** `elon-agi-bot-v2` (yoki boshqa nom)

### 4. ⚙️ ENVIRONMENT VARIABLES

**Quyidagi environment variables qo'shing:**

```
BOT_TOKEN=8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ
CHANNEL_ID=-1002607568935
PORT=8000
```

### 5. 🔧 BUILD SETTINGS

**Build configuration:**
- **Build Command:** `pip install -r requirements.txt`
- **Run Command:** `python main.py`
- **Port:** `8000`
- **Instance Type:** `Nano` (free tier)

### 6. 🚀 DEPLOY

**Deploy tugmasini bosing va kutish:**
- Build process: 2-3 daqiqa
- Deploy process: 1-2 daqiqa
- Health check: 30 soniya

### 7. ✅ VERIFICATION

**Bot ishlashini tekshirish:**

1. **Koyeb URL:** `https://your-app.koyeb.app`
2. **Health check:** `https://your-app.koyeb.app/health`
3. **Telegram bot:** Test message yuboring

## 📊 MONITORING

**Koyeb dashboard:**
- **Logs:** Real-time bot logs
- **Metrics:** CPU, Memory usage
- **Status:** Running/Stopped

**Health endpoints:**
- **Main:** `https://your-app.koyeb.app/`
- **Health:** `https://your-app.koyeb.app/health`

## 🔧 TROUBLESHOOTING

### Common issues:

**1. Build fails:**
- Check `requirements.txt` formatting
- Verify Python version in `runtime.txt`

**2. Bot not responding:**
- Check environment variables
- Verify BOT_TOKEN validity

**3. Port error:**
- Ensure PORT=8000 in environment
- Check Procfile web command

**4. Memory issues:**
- Upgrade from Nano to Micro instance
- Monitor memory usage in dashboard

## 🎯 NATIJA:

**Manual deployment orqali:**
- ✅ Koyeb'da bot 100% ishlaydi
- ✅ 24/7 uzluksiz ishlash
- ✅ Professional hosting
- ✅ Automatic scaling
- ✅ Health monitoring

---

## 💡 QUICK ALTERNATIVE:

**Agar GitHub yo'q bo'lsa:**

1. **Koyeb'da Docker** tanlang
2. **Container image:** `python:3.11-slim`
3. **Command:** `pip install pytelegrambotapi requests && python -c "import requests; exec(requests.get('https://raw.githubusercontent.com/temp/elon-agi-koyeb/main/main.py').text)"`
4. **Environment variables** qo'shing
5. **Deploy** qiling

**Bu usul bilan 5 minutda tayyor!**