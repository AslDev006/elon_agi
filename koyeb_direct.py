#!/usr/bin/env python3
"""
Direct Koyeb deployment using app creation API
GitHub muammosini aylanib o'tish uchun
"""

import os
import requests
import json
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KOYEB_API_TOKEN = os.environ.get("KOYEB_API_TOKEN")
KOYEB_API_BASE = "https://app.koyeb.com/v1"

def create_koyeb_service_direct():
    """Direct service creation without GitHub"""
    
    if not KOYEB_API_TOKEN:
        logger.error("❌ KOYEB_API_TOKEN not found!")
        return False
    
    headers = {
        "Authorization": f"Bearer {KOYEB_API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Read bot code
    with open("koyeb_bot.py", "r", encoding="utf-8") as f:
        bot_code = f.read()
    
    # Create service configuration with Docker
    service_config = {
        "name": f"elon-agi-bot-{int(time.time())}",
        "definition": {
            "name": f"elon-agi-web-{int(time.time())}",
            "type": "WEB",
            "docker": {
                "image": "python:3.11-slim",
                "command": [
                    "sh", "-c", 
                    f"""
cat > bot.py << 'EOFBOT'
{bot_code}
EOFBOT
pip install pytelegrambotapi==4.14.0 requests==2.31.0 python-dotenv==1.0.0
python bot.py
                    """
                ]
            },
            "instance_types": ["nano"],
            "ports": [
                {
                    "port": 8000,
                    "protocol": "HTTP"
                }
            ],
            "env": [
                {
                    "key": "BOT_TOKEN",
                    "value": "8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ"
                },
                {
                    "key": "CHANNEL_ID",
                    "value": "-1002607568935"
                },
                {
                    "key": "PORT",
                    "value": "8000"
                }
            ],
            "scalings": [
                {
                    "min": 1,
                    "max": 1
                }
            ]
        }
    }
    
    try:
        logger.info("🚀 Creating Koyeb service directly...")
        response = requests.post(
            f"{KOYEB_API_BASE}/services",
            headers=headers,
            json=service_config
        )
        
        logger.info(f"Response status: {response.status_code}")
        logger.info(f"Response body: {response.text}")
        
        if response.status_code in [200, 201]:
            service_data = response.json()
            logger.info(f"✅ Service created: {service_data}")
            return service_data
        else:
            logger.error(f"❌ Service creation failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        return None

def create_koyeb_app_alternative():
    """Alternative app creation method"""
    
    headers = {
        "Authorization": f"Bearer {KOYEB_API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Simplified app config
    app_config = {
        "name": f"elon-agi-{int(time.time())}",
        "services": [
            {
                "name": f"web-{int(time.time())}",
                "definition": {
                    "name": f"elon-agi-web-{int(time.time())}",
                    "type": "WEB",
                    "docker": {
                        "image": "python:3.11-slim",
                        "command": ["python", "-c"],
                        "args": [
                            """
import os, subprocess, sys
subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pytelegrambotapi==4.14.0', 'requests==2.31.0'])

# Inline bot code
code = '''
""" + open("koyeb_bot.py", "r", encoding="utf-8").read().replace("'", "\\'") + """
'''

with open('bot.py', 'w') as f:
    f.write(code)

exec(open('bot.py').read())
                            """
                        ]
                    },
                    "instance_types": ["nano"],
                    "ports": [
                        {
                            "port": 8000,
                            "protocol": "HTTP"
                        }
                    ],
                    "env": [
                        {
                            "key": "BOT_TOKEN",
                            "value": "8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ"
                        },
                        {
                            "key": "CHANNEL_ID", 
                            "value": "-1002607568935"
                        },
                        {
                            "key": "PORT",
                            "value": "8000"
                        }
                    ]
                }
            }
        ]
    }
    
    try:
        logger.info("🔄 Trying alternative app creation...")
        response = requests.post(
            f"{KOYEB_API_BASE}/apps",
            headers=headers,
            json=app_config
        )
        
        logger.info(f"Alt response: {response.status_code} - {response.text}")
        
        if response.status_code in [200, 201]:
            app_data = response.json()
            logger.info(f"✅ App created: {app_data}")
            return app_data
        else:
            return None
            
    except Exception as e:
        logger.error(f"❌ Alt error: {e}")
        return None

if __name__ == "__main__":
    logger.info("🚀 Starting direct Koyeb deployment...")
    
    # Try service creation
    result = create_koyeb_service_direct()
    
    if not result:
        # Try app creation
        result = create_koyeb_app_alternative()
    
    if result:
        logger.info("🎉 Deployment successful!")
        logger.info("🌐 Check Koyeb dashboard for service URL")
    else:
        logger.error("❌ All deployment methods failed")
        logger.info("💡 Try manual deployment via Koyeb dashboard")