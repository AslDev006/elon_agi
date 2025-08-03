#!/usr/bin/env python3
"""
GitHub Repository Creator for Koyeb Deployment
GitHub'da repository yaratib, Koyeb bilan bog'lash uchun
"""

import os
import requests
import json
import base64
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

def create_github_repo():
    """GitHub'da repository yaratish"""
    
    if not GITHUB_TOKEN:
        logger.error("❌ GITHUB_TOKEN environment variable not found!")
        return False
    
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    # Repository data with unique name
    import random
    random_suffix = random.randint(1000, 9999)
    repo_name = f"elon-agi-koyeb-{random_suffix}"
    
    repo_data = {
        "name": repo_name,
        "description": "E'lon AGI Bot - Koyeb deployment version",
        "homepage": "https://t.me/elon_agi",
        "private": False,
        "auto_init": True
    }
    
    try:
        # First check user authentication
        user_response = requests.get("https://api.github.com/user", headers=headers)
        if user_response.status_code != 200:
            logger.error(f"❌ GitHub authentication failed: {user_response.status_code}")
            return None
        
        user_info = user_response.json()
        logger.info(f"✅ Authenticated as: {user_info.get('login', 'unknown')}")
        
        logger.info("🚀 Creating GitHub repository...")
        response = requests.post(
            "https://api.github.com/user/repos",
            headers=headers,
            json=repo_data
        )
        
        if response.status_code == 201:
            repo_info = response.json()
            logger.info(f"✅ Repository created: {repo_info['html_url']}")
            return repo_info
        else:
            logger.error(f"❌ Repository creation failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        return None

def upload_file_to_github(repo_full_name, file_path, file_content):
    """GitHub'ga fayl yuklash"""
    
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    # Encode content to base64
    content_encoded = base64.b64encode(file_content.encode('utf-8')).decode('utf-8')
    
    file_data = {
        "message": f"Add {file_path}",
        "content": content_encoded
    }
    
    try:
        response = requests.put(
            f"https://api.github.com/repos/{repo_full_name}/contents/{file_path}",
            headers=headers,
            json=file_data
        )
        
        if response.status_code in [200, 201]:
            logger.info(f"✅ Uploaded: {file_path}")
            return True
        else:
            logger.error(f"❌ Upload failed for {file_path}: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Upload error for {file_path}: {e}")
        return False

def deploy_to_github():
    """Barcha fayllarni GitHub'ga yuklash"""
    
    # Create repository
    repo_info = create_github_repo()
    if not repo_info:
        return False
    
    repo_full_name = repo_info['full_name']
    
    # Files to upload
    files_to_upload = {
        "main.py": open("koyeb_bot.py", "r", encoding="utf-8").read(),
        "requirements.txt": open("koyeb_requirements.txt", "r").read(),
        "Procfile": open("Procfile", "r").read(),
        "runtime.txt": open("runtime.txt", "r").read(),
        "README.md": """# E'lon AGI Bot - Koyeb Deployment

## 🚀 Features
- Advanced Telegram bot for classified ads
- AGI-powered text enhancement
- Photo support (up to 2 images)
- Professional formatting
- Content filtering

## 🌐 Deployment
This bot is optimized for Koyeb cloud platform with:
- HTTP health check endpoints
- Environment variable auto-detection
- Web service integration
- Production-ready logging

## 🔧 Environment Variables
- `BOT_TOKEN`: Telegram Bot API token
- `CHANNEL_ID`: Target channel ID
- `PORT`: Web service port (default: 8000)

## 📱 Usage
1. Start: `/start`
2. Accept terms
3. Send ad text
4. Add photos (optional)
5. Publish to channel

Bot runs 24/7 on Koyeb cloud platform.
"""
    }
    
    # Upload all files
    logger.info("📁 Uploading files to GitHub...")
    success_count = 0
    
    for file_path, content in files_to_upload.items():
        if upload_file_to_github(repo_full_name, file_path, content):
            success_count += 1
    
    if success_count == len(files_to_upload):
        logger.info(f"🎉 All files uploaded successfully!")
        logger.info(f"🌐 Repository: {repo_info['html_url']}")
        logger.info(f"🔗 Clone URL: {repo_info['clone_url']}")
        
        # Deployment instructions
        print("\n" + "="*50)
        print("🚀 KOYEB DEPLOYMENT INSTRUCTIONS:")
        print("="*50)
        print(f"1. Go to: https://app.koyeb.com")
        print(f"2. Click 'Create App'")
        print(f"3. Choose 'GitHub' as source")
        print(f"4. Select repository: {repo_full_name}")
        print(f"5. Set these environment variables:")
        print(f"   BOT_TOKEN=8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ")
        print(f"   CHANNEL_ID=-1002607568935")
        print(f"   PORT=8000")
        print(f"6. Click 'Deploy'")
        print(f"7. Bot will be available at: https://your-app.koyeb.app")
        print("="*50)
        
        return True
    else:
        logger.error(f"❌ Only {success_count}/{len(files_to_upload)} files uploaded")
        return False

if __name__ == "__main__":
    if GITHUB_TOKEN:
        deploy_to_github()
    else:
        print("❌ GITHUB_TOKEN environment variable required")
        print("💡 Get token from: https://github.com/settings/tokens")
        print("💡 Required permissions: repo, user")