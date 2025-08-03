# 🚀 Tezkor Ishga Tushirish - 2 Daqiqada!

## ⚡ SUPER OSON USUL - .env FAYL KERAK EMAS!

### 1. Faqat 2 ta fayl yuklab oling:
- `standalone_bot.py` (barcha kodlar bitta faylda)
- Yoki to'liq loyiha (barcha papkalar bilan)

### 2. Python kutubxonasini o'rnating:
```bash
pip install pyTelegramBotAPI
```

### 3. Ishga tushiring:
```bash
python standalone_bot.py
```

Bot o'zi sizdan Token so'raydi va avtomatik sozlaydi!

## 1. Barcha fayllarni yuklab oling
Replit loyihasidan quyidagi fayllarni kompyuteringizga ko'chiring:

### Asosiy fayllar:
- `simple_bot.py` (asosiy bot)
- `run_local.py` (ishga tushiruvchi)
- `settings.py` (sozlamalar)
- `.env.example` (namuna fayl)

### AGI Core papkasi:
- `agi_core/tahrir.py`
- `agi_core/filters.py` 
- `agi_core/profil.py`
- `agi_core/intelligent_collector.py`

### Utils papkasi:
- `utils/helpers.py`
- `utils/validators.py`

### Database papkasi:
- `database/supabase_client.py`
- `database/models.py`

## 2. Python kutubxonalarini o'rnating

```bash
pip install pyTelegramBotAPI==4.14.0
pip install supabase==2.3.4
pip install requests==2.31.0
pip install python-dotenv==1.0.0
```

## 3. .env fayl yarating

`.env.example` faylini `.env` ga nusxalab, o'z ma'lumotlaringizni kiriting:

```env
BOT_TOKEN=1234567890:AABBccDDee...
CHANNEL_ID=@elon_agi
SUPABASE_URL=https://abcdefgh.supabase.co
SUPABASE_KEY=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

**Bot Token olish:**
1. Telegram'da @BotFather ga boring
2. `/newbot` buyrug'ini yuboring
3. Bot nomini kiriting
4. Token ni `.env` fayliga qo'ying

## 4. Ishga tushiring

```bash
python run_local.py
```

## Xatolik bo'lsa:

### "ModuleNotFoundError: No module named 'pyTelegramBotAPI'"
```bash
pip install pyTelegramBotAPI
```

### "BOT_TOKEN topilmadi"
`.env` faylidagi `BOT_TOKEN` ni to'g'ri kiritdingizmi tekshiring

### "Kanal xatosi"
- Bot ni @elon_agi kanaliga admin qiling
- Yoki o'z kanalingiz ID sini kiriting

## Muvaffaqiyat belgisi:
```
🚀 E'lon AGI Bot ishga tushmoqda...
📺 Kanal: @elon_agi
✅ Kanal topildi: E'lon AGI
🤖 Bot ishga tushdi. Ctrl+C bilan to'xtatish...
```

Agar bu xabarni ko'rsangiz - HAMMASI TAYYOR! 🎉