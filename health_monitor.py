#!/usr/bin/env python3
"""
Bot Sog'lik Monitorizatsiya Tizimi
"""

import time
import requests
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - HealthMonitor - %(message)s')
logger = logging.getLogger(__name__)

def ping_bot():
    """Bot'ning sog'ligini tekshirish"""
    try:
        # Bot'ning ishlashini tekshirish uchun simple request
        response = requests.get('https://api.telegram.org/bot8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ/getMe', timeout=10)
        
        if response.status_code == 200:
            logger.info("💚 Bot API javob bermoqda")
            return True
        else:
            logger.warning(f"⚠️ Bot API xatosi: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        logger.error(f"❌ Bot bilan aloqa yo'q: {e}")
        return False

def health_check_loop():
    """Sog'lik tekshiruvi tsikli"""
    logger.info("🏥 Sog'lik monitorizatsiyasi boshlandi")
    
    while True:
        try:
            current_time = datetime.now().strftime('%H:%M:%S')
            logger.info(f"🔍 {current_time} - Sog'lik tekshiruvi...")
            
            if ping_bot():
                logger.info("✅ Bot sog'lom")
            else:
                logger.warning("🚨 Bot muammosi aniqlandi!")
            
            # 60 soniya kutish
            time.sleep(60)
            
        except KeyboardInterrupt:
            logger.info("🛑 Monitoring to'xtatildi")
            break
        except Exception as e:
            logger.error(f"❌ Monitoring xatosi: {e}")
            time.sleep(30)

if __name__ == "__main__":
    health_check_loop()