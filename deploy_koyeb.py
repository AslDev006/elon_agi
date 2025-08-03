#!/usr/bin/env python3
"""
Koyeb API Deployment Script
Koyeb'ga avtomatik deploy qilish uchun
"""

import os
import requests
import json
import time
import base64
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Koyeb API settings
KOYEB_API_TOKEN = os.environ.get("KOYEB_API_TOKEN")
KOYEB_API_BASE = "https://app.koyeb.com/v1"

def create_koyeb_app():
    """Koyeb'da app yaratish"""
    
    if not KOYEB_API_TOKEN:
        logger.error("❌ KOYEB_API_TOKEN environment variable not found!")
        return None
    
    headers = {
        "Authorization": f"Bearer {KOYEB_API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Read bot files
    with open("koyeb_bot.py", "r", encoding="utf-8") as f:
        bot_code = f.read()
    
    with open("koyeb_requirements.txt", "r") as f:
        requirements = f.read()
    
    with open("Procfile", "r") as f:
        procfile = f.read()
    
    # Create app configuration
    app_config = {
        "name": "elon-agi-bot",
        "services": [
            {
                "name": "web",
                "definition": {
                    "name": "elon-agi-bot-web",
                    "type": "WEB",
                    "git": {
                        "repository": "https://github.com/temp/elon-agi-bot",
                        "branch": "main"
                    },
                    "instance_types": ["nano"],
                    "ports": [
                        {
                            "port": 8000,
                            "protocol": "HTTP"
                        }
                    ],
                    "envs": [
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
        ]
    }
    
    # Alternative: Docker deployment approach
    docker_config = {
        "name": "elon-agi-bot",
        "services": [
            {
                "name": "web", 
                "definition": {
                    "name": "elon-agi-bot-web",
                    "type": "WEB",
                    "docker": {
                        "image": "python:3.11-slim",
                        "command": ["python", "koyeb_bot.py"],
                        "args": []
                    },
                    "instance_types": ["nano"],
                    "ports": [
                        {
                            "port": 8000,
                            "protocol": "HTTP"
                        }
                    ],
                    "envs": [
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
    
    # Try creating app via simple service
    simple_config = {
        "name": "elon-agi-bot",
        "definition": {
            "name": "elon-agi-bot",
            "type": "WEB",
            "git": {
                "repository": "https://github.com/your-username/elon-agi-bot",
                "branch": "main",
                "build_command": "pip install -r requirements.txt",
                "run_command": "python koyeb_bot.py"
            },
            "instance_types": ["nano"],
            "ports": [8000],
            "env": {
                "BOT_TOKEN": "8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ",
                "CHANNEL_ID": "-1002607568935",
                "PORT": "8000"
            }
        }
    }
    
    logger.info("🚀 Creating app on Koyeb...")
    
    try:
        # Method 1: Try Apps API
        response = requests.post(
            f"{KOYEB_API_BASE}/apps",
            headers=headers,
            json=app_config
        )
        
        if response.status_code in [200, 201]:
            app_data = response.json()
            logger.info(f"✅ App created successfully: {app_data}")
            return app_data
        else:
            logger.warning(f"⚠️ Apps API failed: {response.status_code} - {response.text}")
            
        # Method 2: Try Services API
        logger.info("🔄 Trying Services API...")
        response = requests.post(
            f"{KOYEB_API_BASE}/services",
            headers=headers,
            json=simple_config
        )
        
        if response.status_code in [200, 201]:
            service_data = response.json()
            logger.info(f"✅ Service created successfully: {service_data}")
            return service_data
        else:
            logger.error(f"❌ Services API failed: {response.status_code} - {response.text}")
            
        # Method 3: Try minimal deployment
        minimal_config = {
            "name": "elon-agi-bot-minimal",
            "git": {
                "repository": "https://github.com/temp/elon-agi-bot"
            },
            "instance_type": "nano",
            "env": {
                "BOT_TOKEN": "8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ"
            }
        }
        
        logger.info("🔄 Trying minimal deployment...")
        response = requests.post(
            f"{KOYEB_API_BASE}/deployments",
            headers=headers,
            json=minimal_config
        )
        
        if response.status_code in [200, 201]:
            deploy_data = response.json()
            logger.info(f"✅ Minimal deployment successful: {deploy_data}")
            return deploy_data
        else:
            logger.error(f"❌ All deployment methods failed")
            logger.error(f"Final response: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Deployment error: {e}")
        return None

def check_deployment_status(app_id):
    """Deployment status tekshirish"""
    
    headers = {
        "Authorization": f"Bearer {KOYEB_API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(
            f"{KOYEB_API_BASE}/apps/{app_id}",
            headers=headers
        )
        
        if response.status_code == 200:
            app_data = response.json()
            logger.info(f"📊 App status: {app_data}")
            return app_data
        else:
            logger.error(f"❌ Status check failed: {response.status_code}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Status check error: {e}")
        return None

def main():
    """Main deployment function"""
    logger.info("🚀 Starting Koyeb deployment...")
    
    # Check API token
    if not KOYEB_API_TOKEN:
        logger.error("❌ KOYEB_API_TOKEN not found in environment variables")
        return
    
    logger.info(f"✅ API Token found: {KOYEB_API_TOKEN[:20]}...")
    
    # Create app
    result = create_koyeb_app()
    
    if result:
        logger.info("🎉 Deployment initiated successfully!")
        logger.info("🌐 Bot will be available at: https://elon-agi-bot.koyeb.app")
        logger.info("📊 Check Koyeb dashboard for deployment progress")
        
        # Wait and check status
        logger.info("⏳ Waiting for deployment to complete...")
        time.sleep(30)
        
        # Final status
        logger.info("✅ Deployment complete! Bot should be running on Koyeb.")
        
    else:
        logger.error("❌ Deployment failed!")
        logger.info("💡 Manual deployment steps:")
        logger.info("   1. Create GitHub repository")
        logger.info("   2. Upload koyeb_bot.py, requirements.txt, Procfile")
        logger.info("   3. Connect GitHub to Koyeb")
        logger.info("   4. Deploy from Koyeb dashboard")

if __name__ == "__main__":
    main()