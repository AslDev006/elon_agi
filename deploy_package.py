#!/usr/bin/env python3
"""
Production Deployment Package Creator
Replit tashqarida uzluksiz ishlash uchun
"""

import os
import shutil
import tarfile
from datetime import datetime

def create_deployment_package():
    """Production deployment paketi yaratish"""
    print("📦 Production deployment paketi yaratilmoqda...")
    
    # Package directory yaratish
    package_dir = "elon_agi_production_package"
    if os.path.exists(package_dir):
        shutil.rmtree(package_dir)
    os.makedirs(package_dir)
    
    # Kerakli fayllarni ko'chirish
    files_to_copy = [
        "production_bot.py",
        "keep_alive.py",
        "agi_core/",
        "database/",
        "utils/",
        "settings.py",
        "requirements_production.txt",
        "elon-agi-bot.service",
        "docker-compose.production.yml", 
        "Dockerfile.production",
        "install_systemd.sh",
        "run_docker.sh"
    ]
    
    print("📁 Fayllar ko'chirilmoqda...")
    for item in files_to_copy:
        src = item
        dst = os.path.join(package_dir, item)
        
        if os.path.isdir(src):
            shutil.copytree(src, dst)
        elif os.path.isfile(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
        else:
            print(f"⚠️ {item} topilmadi, o'tkazib yuborilmoqda")
    
    # README yaratish
    readme_content = """# E'lon AGI Bot - Production Deployment

## 🚀 QUICK START (3 usul):

### 1. SYSTEMD SERVICE (Ubuntu/Debian)
```bash
chmod +x install_systemd.sh
./install_systemd.sh
```

### 2. DOCKER CONTAINER
```bash
chmod +x run_docker.sh
./run_docker.sh
```

### 3. SIMPLE PYTHON
```bash
pip3 install -r requirements_production.txt
python3 keep_alive.py
```

## 🛡️ UZLUKSIZ ISHLASH GARANTIYASI:

- ✅ Keep Alive tizimi - avtomatik qayta ishga tushirish
- ✅ Systemd/Docker - process crash recovery
- ✅ Network error handling - smart retry logic
- ✅ Boot time auto-start - server restart bo'lsa ham
- ✅ 24/7 monitoring - health checks har 30 soniyada

## 📋 BOSHQARUV:

### Systemd:
```bash
sudo systemctl start/stop/restart elon-agi-bot
sudo journalctl -u elon-agi-bot -f
```

### Docker:
```bash
docker logs elon-agi-bot -f
docker restart elon-agi-bot
```

Bot endi hech qachon uxlamaydi!
"""
    
    with open(os.path.join(package_dir, "README.md"), "w") as f:
        f.write(readme_content)
    
    # .env example yaratish
    env_example = """# E'lon AGI Bot Environment Variables
BOT_TOKEN=8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ
CHANNEL_ID=-1002607568935
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_key_here
"""
    
    with open(os.path.join(package_dir, ".env.example"), "w") as f:
        f.write(env_example)
    
    # Tar archive yaratish
    archive_name = "elon_agi_production_package.tar.gz"
    print(f"🗜️ Archive yaratilmoqda: {archive_name}")
    
    with tarfile.open(archive_name, "w:gz") as tar:
        tar.add(package_dir, arcname="elon_agi_bot")
    
    # Cleanup
    shutil.rmtree(package_dir)
    
    print(f"✅ Production package tayyor: {archive_name}")
    print(f"📊 Fayl hajmi: {os.path.getsize(archive_name) / 1024:.1f} KB")
    
    return archive_name

if __name__ == "__main__":
    package_file = create_deployment_package()
    print(f"\n🎉 DEPLOYMENT PACKAGE TAYYOR!")
    print(f"📦 Fayl: {package_file}")
    print(f"📋 Ishlatish:")
    print(f"   1. Serverga yuklab oling")
    print(f"   2. tar -xzf {package_file}")
    print(f"   3. cd elon_agi_bot")
    print(f"   4. ./install_systemd.sh yoki ./run_docker.sh")
    print(f"   5. Bot uzluksiz ishlaydi!")