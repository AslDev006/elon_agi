# E'lon AGI Bot

## Overview
E'lon AGI Bot is a professional Telegram bot (@elon_agi_bot) for classified ads powered by custom AGI technology. The bot receives ad texts from users, uses AGI to intelligently analyze and enhance them, filters inappropriate content, asks follow-up questions for incomplete information, and posts professionally formatted ads to a Telegram channel (@elon_agi). Features include Uzbek language interface with human-like text editing capabilities, mandatory user agreement system, support for up to 2 images per ad with media group functionality, clean professional formatting for channel posts, advanced content filtering, and 24/7 operation with intelligent context-aware security.

## Recent Changes (August 2025)
- ✅ **Complete Photo Upload System**: Users can add up to 2 photos per ad with professional media group formatting
- ✅ **Button-Based Interface**: Replaced text commands with intuitive buttons for photo upload workflow
- ✅ **Enhanced Price Detection**: Smart recognition of Uzbek price formats including "3 mln. so'm" patterns
- ✅ **Advanced Security Filter**: Intelligent spam protection that allows legitimate tech terms while blocking actual spam
- ✅ **Optimized Code Structure**: Removed duplicates, fixed LSP errors, streamlined webhook handling
- ✅ **Professional Channel Formatting**: Single photos with captions, multiple photos as media groups
- ✅ **Smart Content Filtering**: AGI-powered filtering blocks illegal content, political statements while allowing legitimate ads

## User Preferences
Preferred communication style: Simple, everyday language.

## System Architecture
The application features a modular architecture with distinct layers for clear separation of concerns. It operates as a single-threaded Telegram bot, processing messages sequentially.

### Core Architectural Patterns and Design Decisions:
- **Modular Design**: Separated into Bot Layer, AGI Core, Database Layer, and Utilities.
- **Sequential Processing**: User interactions are handled one by one, triggering AI workflows.
- **AI-Powered Workflows**: Integrates advanced AGI capabilities for content analysis, completeness checks, text enhancement, categorization, user profiling, and professional formatting.
- **Robustness**: Designed for continuous operation with comprehensive error handling, auto-recovery mechanisms, and stateless user session management (states stored in memory for single-instance deployments).
- **Scalability**: While single-threaded, database operations are async-ready, supporting moderate loads.
- **Security**: Includes robust content moderation (e.g., filtering illegal content, political statements, human trafficking detection) and a user trust scoring system to prevent abuse and ensure legal compliance with mandatory user agreements.
- **UI/UX Decisions**: Incorporates interactive start buttons, professional formatting with emojis and structured text, and clear feedback mechanisms for users.

### Technical Implementations & Feature Specifications:
- **Telegram Bot Interface**: Main entry point for user interaction, handling commands and messages.
- **AGI Core Module**: Contains AI capabilities for text formatting (`tahrir.py`), content moderation (`filters.py`), and user profile management (`profil.py`). This includes sophisticated algorithms for spell correction, contextual understanding, and category-specific formatting.
- **Database Layer**: Manages data persistence via Supabase, including user and advertisement models.
- **Utilities**: Provides helper functions for ID generation, text cleaning, and input validation (e.g., phone numbers, text length).
- **Advertisement Features**: Supports posting up to two images per ad, detects and intelligently asks for missing information (price, contact, condition), and applies category-specific professional formatting.
- **Content Filtering**: Employs an advanced content filter to block inappropriate, illegal, or political content, with real-time quality assessment and trust-based penalties for violations.
- **Legal Compliance**: Enforces mandatory user agreements at the start of interaction, with strict blocking for non-acceptance and logging of agreement states.
- **Deployment Optimizations**: Designed for efficient deployment on Repl.it and external cloud platforms, emphasizing a clean, optimized codebase with minimal dependencies for production readiness.

## External Dependencies

### Core Dependencies
- **PyTeleBot**: Python wrapper for the Telegram Bot API.
- **Supabase**: Backend-as-a-Service used for data storage and user management.
- **Python Standard Library**: Utilized for fundamental operations like logging, datetime, regular expressions, and string manipulation.

### Environment Variables
- `BOT_TOKEN`: Telegram Bot API token.
- `CHANNEL_ID`: Target Telegram channel for publishing advertisements.
- `SUPABASE_URL`: Supabase project URL.
- `SUPABASE_KEY`: Supabase anonymous key.