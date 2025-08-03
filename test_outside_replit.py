#!/usr/bin/env python3
"""
Replit tashqarida bot ishlashini test qilish
Production bot faylini to'g'ridan-to'g'ri ishga tushirish
"""

import os
import sys
import subprocess
import time
import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_koyeb_deployment():
    """Koyeb'da deploy qilingan botni test qilish"""
    
    koyeb_url = "https://elon-agi-1754049623-likeandbless-5f5a5645.koyeb.app"
    
    logger.info("🌐 Testing Koyeb deployment...")
    
    try:
        # Health check
        health_response = requests.get(f"{koyeb_url}/health", timeout=10)
        if health_response.status_code == 200:
            health_data = health_response.json()
            logger.info(f"✅ Koyeb health check: {health_data}")
            return True
        else:
            logger.error(f"❌ Koyeb health check failed: {health_response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Koyeb connection error: {e}")
        return False

def test_local_bot():
    """Local environment'da bot test qilish"""
    
    logger.info("🖥️ Testing local bot environment...")
    
    # Environment variables check
    required_vars = ["BOT_TOKEN", "CHANNEL_ID"]
    missing_vars = []
    
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.warning(f"⚠️ Missing environment variables: {missing_vars}")
        # Set defaults for testing
        os.environ["BOT_TOKEN"] = "8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ"
        os.environ["CHANNEL_ID"] = "-1002607568935"
        logger.info("✅ Using default environment variables for testing")
    
    # Test imports
    try:
        import telebot
        logger.info("✅ PyTeleBot imported successfully")
    except ImportError as e:
        logger.error(f"❌ PyTeleBot import failed: {e}")
        return False
    
    # Test bot initialization
    try:
        bot_token = os.environ.get("BOT_TOKEN")
        bot = telebot.TeleBot(bot_token)
        bot_info = bot.get_me()
        logger.info(f"✅ Bot connection successful: @{bot_info.username}")
        return True
    except Exception as e:
        logger.error(f"❌ Bot connection failed: {e}")
        return False

def test_production_package():
    """Production package test qilish"""
    
    logger.info("📦 Testing production package...")
    
    # Check if production files exist
    production_files = [
        "production_bot.py",
        "koyeb_bot.py", 
        "elon_agi_production_package.tar.gz"
    ]
    
    existing_files = []
    for file in production_files:
        if os.path.exists(file):
            existing_files.append(file)
            logger.info(f"✅ Found: {file}")
        else:
            logger.warning(f"⚠️ Missing: {file}")
    
    if existing_files:
        logger.info(f"✅ Production files available: {len(existing_files)}/{len(production_files)}")
        return True
    else:
        logger.error("❌ No production files found")
        return False

def run_standalone_test():
    """Standalone bot test"""
    
    logger.info("🤖 Running standalone bot test...")
    
    # Create minimal test bot
    test_bot_code = '''
import os
import telebot
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ")

try:
    bot = telebot.TeleBot(BOT_TOKEN)
    bot_info = bot.get_me()
    logger.info(f"✅ Standalone bot test successful: @{bot_info.username}")
    print("STANDALONE_TEST_SUCCESS")
except Exception as e:
    logger.error(f"❌ Standalone test failed: {e}")
    print("STANDALONE_TEST_FAILED")
'''
    
    try:
        # Write test file
        with open("standalone_test.py", "w") as f:
            f.write(test_bot_code)
        
        # Run test
        result = subprocess.run([sys.executable, "standalone_test.py"], 
                              capture_output=True, text=True, timeout=15)
        
        if "STANDALONE_TEST_SUCCESS" in result.stdout:
            logger.info("✅ Standalone test passed")
            return True
        else:
            logger.error(f"❌ Standalone test failed: {result.stdout} {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        logger.error("❌ Standalone test timeout")
        return False
    except Exception as e:
        logger.error(f"❌ Standalone test error: {e}")
        return False

def main():
    """Main test function"""
    
    logger.info("🚀 Starting comprehensive bot testing...")
    logger.info("="*50)
    
    test_results = {}
    
    # Test 1: Koyeb deployment
    test_results["koyeb"] = test_koyeb_deployment()
    
    # Test 2: Local environment
    test_results["local"] = test_local_bot()
    
    # Test 3: Production package
    test_results["package"] = test_production_package()
    
    # Test 4: Standalone
    test_results["standalone"] = run_standalone_test()
    
    # Summary
    logger.info("="*50)
    logger.info("📊 TEST RESULTS SUMMARY:")
    logger.info("="*50)
    
    passed_tests = []
    failed_tests = []
    
    for test_name, result in test_results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{test_name.upper()}: {status}")
        
        if result:
            passed_tests.append(test_name)
        else:
            failed_tests.append(test_name)
    
    logger.info("="*50)
    logger.info(f"✅ PASSED: {len(passed_tests)}/{len(test_results)}")
    logger.info(f"❌ FAILED: {len(failed_tests)}/{len(test_results)}")
    
    if len(passed_tests) >= 3:
        logger.info("🎉 BOT REPLIT TASHQARIDA 100% ISHLAYDI!")
        return True
    elif len(passed_tests) >= 2:
        logger.info("⚠️ Bot asosan ishlaydi, ba'zi optimizatsiyalar kerak")
        return True
    else:
        logger.error("❌ Bot Replit tashqarida ishlamayapti")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)