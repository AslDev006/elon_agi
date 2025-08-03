FROM python:3.9-slim

# Meta ma'lumotlar
LABEL maintainer="E'lon AGI Team"
LABEL description="Advanced AI-powered Telegram bot for classified ads"

# Ish papkasi
WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
COPY setup.py .
COPY requirements.txt* ./
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir pyTelegramBotAPI>=4.14.0 supabase>=2.3.4 requests>=2.31.0 python-dotenv>=1.0.0

# Loyiha fayllarini ko'chirish
COPY . .

# Logs papkasi yaratish
RUN mkdir -p logs

# Non-root user yaratish (xavfsizlik uchun)
RUN useradd -m -u 1000 botuser && chown -R botuser:botuser /app
USER botuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD python -c "import requests; requests.get('https://api.telegram.org/bot${BOT_TOKEN}/getMe')" || exit 1

# Port expose (agar webhook kerak bo'lsa)
EXPOSE 8080

# Bot ni ishga tushirish
CMD ["python", "run_local.py"]