#!/usr/bin/env python3
"""
Keep Alive Sistema - Replit'da uzluksiz ishlash uchun
"""

import time
import subprocess
import sys
import logging
import os
from datetime import datetime

# Logging setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - KeepAlive - %(message)s')
logger = logging.getLogger(__name__)

def is_replit():
    """Replit muhitini aniqlash"""
    return os.getenv('REPL_ID') is not None

def restart_bot():
    """Bot'ni qayta ishga tushirish"""
    try:
        logger.info("🔄 Bot qayta ishga tushirilmoqda...")
        
        # Eski jarayonlarni to'xtatish
        try:
            subprocess.run(['pkill', '-f', 'production_bot.py'], check=False)
            time.sleep(2)
        except:
            pass
        
        # Yangi jarayonni boshlash
        process = subprocess.Popen([sys.executable, 'production_bot.py'], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
        
        logger.info(f"✅ Bot ishga tushdi, PID: {process.pid}")
        return process
        
    except Exception as e:
        logger.error(f"❌ Bot qayta ishga tushirishda xato: {e}")
        return None

def check_bot_health():
    """Bot'ning ishlashini tekshirish"""
    try:
        # production_bot.py jarayoni mavjudligini tekshirish
        result = subprocess.run(['pgrep', '-f', 'production_bot.py'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            pids = result.stdout.strip().split('\n')
            logger.info(f"💚 Bot ishlayapti, PID(s): {', '.join(pids)}")
            return True
        else:
            logger.warning("⚠️ Bot jarayoni topilmadi")
            return False
            
    except Exception as e:
        logger.error(f"❌ Bot health check xatosi: {e}")
        return False

def keep_alive_loop():
    """Uzluksiz ishlatish tsikli"""
    logger.info("🔄 Keep Alive tizimi boshlandi")
    
    if not is_replit():
        logger.info("🌐 Replit tashqarida ishlayapti - keep-alive faol")
        # Replit tashqarida ham ishlaydi
    
    restart_count = 0
    max_restarts = 100
    
    # Birinchi marta bot'ni ishga tushirish
    bot_process = restart_bot()
    
    while restart_count < max_restarts:
        try:
            time.sleep(30)  # 30 soniyada bir tekshirish
            
            current_time = datetime.now().strftime('%H:%M:%S')
            logger.info(f"🔍 {current_time} - Bot holati tekshirilmoqda...")
            
            if not check_bot_health():
                restart_count += 1
                logger.warning(f"🚨 Bot ishlamayapti! Qayta ishga tushirish #{restart_count}")
                
                bot_process = restart_bot()
                
                if bot_process:
                    # Qayta ishga tushgandan keyin 60 soniya kutish
                    logger.info("⏳ Bot stabilizatsiya uchun 60 soniya kutilmoqda...")
                    time.sleep(60)
                else:
                    logger.error("❌ Bot qayta ishga tushmadi, 120 soniya kutib qayta uriniladi")
                    time.sleep(120)
            else:
                # Bot ishlayapti, restart count'ni reset qilish
                if restart_count > 0:
                    logger.info("✅ Bot barqaror ishlayapti, restart counter reset")
                    restart_count = 0
                
        except KeyboardInterrupt:
            logger.info("🛑 Keep Alive to'xtatildi")
            break
        except Exception as e:
            logger.error(f"❌ Keep Alive loop xatosi: {e}")
            time.sleep(60)
    
    logger.info(f"🏁 Keep Alive tugadi. Jami restart: {restart_count}")

if __name__ == "__main__":
    keep_alive_loop()