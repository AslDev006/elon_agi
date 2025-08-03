#!/usr/bin/env python3
"""
Enterprise Auto-Restart System
100% uzluksiz ishlash kafolati
"""

import time
import subprocess
import sys
import logging
import os
import signal
import threading
from datetime import datetime

# Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - AutoRestart - %(message)s')
logger = logging.getLogger(__name__)

class BotWatchdog:
    def __init__(self):
        self.bot_process = None
        self.is_running = True
        self.restart_count = 0
        self.max_restarts = 1000
        self.heartbeat_file = "/tmp/bot_heartbeat.txt"
        
    def cleanup_old_processes(self):
        """Eski bot processlarini tozalash"""
        try:
            # Barcha eski python processlarni topish
            result = subprocess.run(['pgrep', '-f', 'production_bot.py'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                pids = result.stdout.strip().split('\n')
                for pid in pids:
                    try:
                        os.kill(int(pid), signal.SIGTERM)
                        logger.info(f"🗑️ Eski process to'xtatildi: {pid}")
                    except:
                        pass
                time.sleep(3)
        except:
            pass
    
    def start_bot(self):
        """Bot'ni ishga tushirish"""
        try:
            logger.info("🚀 Bot ishga tushirilmoqda...")
            
            # Eski processlarni tozalash
            self.cleanup_old_processes()
            
            # Yangi process yaratish
            self.bot_process = subprocess.Popen(
                [sys.executable, 'production_bot.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid  # Process group yaratish
            )
            
            logger.info(f"✅ Bot ishga tushdi, PID: {self.bot_process.pid}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Bot ishga tushirishda xato: {e}")
            return False
    
    def is_bot_alive(self):
        """Bot'ning hayotiy belgisini tekshirish"""
        try:
            # Process tekshirish
            if self.bot_process and self.bot_process.poll() is None:
                # Heartbeat file tekshirish
                if os.path.exists(self.heartbeat_file):
                    # File yangilangan vaqtni tekshirish
                    file_time = os.path.getmtime(self.heartbeat_file)
                    current_time = time.time()
                    
                    # 120 soniyadan eski bo'lsa, bot o'lgan
                    if current_time - file_time < 120:
                        return True
                    else:
                        logger.warning("⚠️ Heartbeat eski - bot javob bermayapti")
                        return False
                else:
                    # Heartbeat file yo'q - bot yangi ishga tushgan bo'lishi mumkin
                    if time.time() - getattr(self, 'bot_start_time', time.time()) < 60:
                        return True
                    logger.warning("⚠️ Heartbeat file yo'q")
                    return False
            else:
                logger.warning("⚠️ Bot processi tugagan")
                return False
                
        except Exception as e:
            logger.error(f"❌ Bot hayotiy belgi tekshiruvi xatosi: {e}")
            return False
    
    def kill_bot(self):
        """Bot'ni majburiy to'xtatish"""
        try:
            if self.bot_process:
                # Process group'ni to'xtatish
                os.killpg(os.getpgid(self.bot_process.pid), signal.SIGTERM)
                time.sleep(5)
                
                # Agar hali ham ishlayotgan bo'lsa, SIGKILL
                if self.bot_process.poll() is None:
                    os.killpg(os.getpgid(self.bot_process.pid), signal.SIGKILL)
                    logger.info("🔨 Bot majburiy to'xtatildi")
                    
        except Exception as e:
            logger.error(f"❌ Bot to'xtatishda xato: {e}")
    
    def restart_bot(self):
        """Bot'ni qayta ishga tushirish"""
        self.restart_count += 1
        logger.warning(f"🔄 Bot qayta ishga tushirish #{self.restart_count}")
        
        # Eski bot'ni to'xtatish
        self.kill_bot()
        time.sleep(5)
        
        # Yangi bot'ni ishga tushirish
        self.bot_start_time = time.time()
        return self.start_bot()
    
    def run_watchdog(self):
        """Watchdog tsikli"""
        logger.info("🐕 Watchdog tizimi boshlandi")
        
        # Birinchi ishga tushirish
        if not self.start_bot():
            logger.error("❌ Bot ishga tushmadi!")
            return
        
        self.bot_start_time = time.time()
        
        while self.is_running and self.restart_count < self.max_restarts:
            try:
                time.sleep(30)  # 30 soniyada tekshirish
                
                current_time = datetime.now().strftime('%H:%M:%S')
                logger.info(f"🔍 {current_time} - Bot holati tekshirilmoqda...")
                
                if not self.is_bot_alive():
                    logger.warning("🚨 Bot ishlamayapti!")
                    
                    if not self.restart_bot():
                        logger.error("❌ Bot qayta ishga tushmadi!")
                        # 60 soniya kutib qayta urinish
                        time.sleep(60)
                    else:
                        # Stabilizatsiya uchun kutish
                        time.sleep(30)
                else:
                    logger.info("💚 Bot ishlayapti")
                    
            except KeyboardInterrupt:
                logger.info("🛑 Watchdog to'xtatildi")
                self.is_running = False
                self.kill_bot()
                break
            except Exception as e:
                logger.error(f"❌ Watchdog xatosi: {e}")
                time.sleep(60)
        
        logger.info(f"🏁 Watchdog tugadi. Jami restart: {self.restart_count}")

def signal_handler(signum, frame):
    """Signal handler"""
    logger.info("🛑 Signal qabul qilindi, tizim to'xtatilmoqda...")
    sys.exit(0)

def main():
    """Asosiy funksiya"""
    # Signal handlerlarni o'rnatish
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    logger.info("🔄 Enterprise Auto-Restart System")
    
    # Watchdog yaratish va ishga tushirish
    watchdog = BotWatchdog()
    watchdog.run_watchdog()

if __name__ == "__main__":
    main()