#!/usr/bin/env python3
"""
E'lon AGI Bot Setup Script
Replit tashqarisida ishga tushirish uchun
"""

from setuptools import setup, find_packages

setup(
    name="elon-agi-bot",
    version="1.0.0",
    description="Advanced AI-powered Telegram bot for classified ads",
    author="E'lon AGI Team",
    packages=find_packages(),
    install_requires=[
        "pyTelegramBotAPI>=4.14.0",
        "supabase>=2.3.4", 
        "requests>=2.31.0",
        "python-dotenv>=1.0.0"
    ],
    python_requires=">=3.8",
    entry_points={
        'console_scripts': [
            'elon-agi-bot=simple_bot:main',
        ],
    },
)