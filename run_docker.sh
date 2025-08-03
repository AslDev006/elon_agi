#!/bin/bash
# E'lon AGI Bot - Docker bilan ishga tushirish

echo "🐳 E'lon AGI Bot Docker bilan ishga tushirilmoqda..."

# Docker va docker-compose mavjudligini tekshirish
if ! command -v docker &> /dev/null; then
    echo "❌ Docker o'rnatilmagan. Docker o'rnatish:"
    echo "curl -fsSL https://get.docker.com -o get-docker.sh"
    echo "sudo sh get-docker.sh"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose o'rnatilmagan. O'rnatish:"
    echo "sudo apt install docker-compose-plugin"
    exit 1
fi

# Dockerfile ko'chirish
cp Dockerfile.production Dockerfile

# Docker image qurish
echo "🔨 Docker image qurilmoqda..."
docker build -t elon-agi-bot .

# Eski container to'xtatish
echo "🛑 Eski container to'xtatilmoqda..."
docker stop elon-agi-bot 2>/dev/null || true
docker rm elon-agi-bot 2>/dev/null || true

# Yangi container ishga tushirish
echo "🚀 Yangi container ishga tushirilmoqda..."
docker run -d \
  --name elon-agi-bot \
  --restart unless-stopped \
  -e BOT_TOKEN=8421246017:AAEvMnuGpvCp8qXaRdmNfNl4Cc-wXO0lFNQ \
  -e CHANNEL_ID=-1002607568935 \
  -v $(pwd)/logs:/app/logs \
  elon-agi-bot

# Status ko'rsatish
echo ""
echo "📊 Container holati:"
docker ps | grep elon-agi-bot

echo ""
echo "✅ E'lon AGI Bot Docker'da ishga tushdi!"
echo ""
echo "📋 Boshqaruv buyruqlari:"
echo "docker logs elon-agi-bot -f           # Loglar ko'rish"
echo "docker restart elon-agi-bot           # Qayta ishga tushirish"
echo "docker stop elon-agi-bot              # To'xtatish"
echo "docker start elon-agi-bot             # Ishga tushirish"