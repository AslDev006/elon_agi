"""
Supabase Client konfiguratsiyasi
E'lon AGI bot uchun ma'lumotlar bazasi bog'lanishi
"""
import os
import logging
from datetime import datetime

# Supabase kutubxonasini import qilish
try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    # Agar supabase kutubxonasi o'rnatilmagan bo'lsa, requests bilan ishlash
    SUPABASE_AVAILABLE = False
    create_client = None
    Client = None

import requests
import json

logger = logging.getLogger(__name__)

class SupabaseClient:
    """Supabase bilan ishlash uchun client class"""
    
    def __init__(self, url=None, key=None):
        self.url = url or os.getenv("SUPABASE_URL")
        self.key = key or os.getenv("SUPABASE_KEY")
        self.client = None
        
        if not self.url or not self.key:
            logger.warning("Supabase URL yoki KEY ko'rsatilmagan")
            return
        
        if SUPABASE_AVAILABLE and create_client:
            try:
                # Supabase kutubxonasi mavjud bo'lsa
                self.client = create_client(self.url, self.key)
                logger.info("Supabase client muvaffaqiyatli yaratildi")
            except Exception as e:
                logger.error(f"Supabase client yaratishda xatolik: {str(e)}")
                self.client = None
        else:
            # Supabase kutubxonasi yo'q bo'lsa, REST API ishlatamiz
            logger.info("Supabase kutubxonasi topilmadi, REST API ishlatiladi")
            self.client = None
    
    def table(self, table_name):
        """Table obyektini olish"""
        if self.client:
            return self.client.table(table_name)
        else:
            return SupabaseTable(self.url, self.key, table_name)
    
    def is_connected(self):
        """Bog'lanish holatini tekshirish"""
        try:
            # Test so'rovi yuborish
            response = self.table("users").select("*").limit(1).execute()
            return True
        except:
            return False

class SupabaseTable:
    """Supabase jadval uchun REST API wrapper"""
    
    def __init__(self, url, key, table_name):
        self.url = url
        self.key = key
        self.table_name = table_name
        self.headers = {
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json"
        }
        self._select_fields = "*"
        self._filters = []
        self._limit_value = None
        self._order_by = None
    
    def select(self, fields="*"):
        """SELECT so'rovi"""
        self._select_fields = fields
        return self
    
    def eq(self, column, value):
        """WHERE column = value"""
        self._filters.append(f"{column}=eq.{value}")
        return self
    
    def gte(self, column, value):
        """WHERE column >= value"""
        self._filters.append(f"{column}=gte.{value}")
        return self
    
    def lte(self, column, value):
        """WHERE column <= value"""
        self._filters.append(f"{column}=lte.{value}")
        return self
    
    def limit(self, count):
        """LIMIT"""
        self._limit_value = count
        return self
    
    def order(self, column, desc=False):
        """ORDER BY"""
        self._order_by = f"{column}.{'desc' if desc else 'asc'}"
        return self
    
    def execute(self):
        """So'rovni bajarish"""
        try:
            url = f"{self.url}/rest/v1/{self.table_name}"
            params = {"select": self._select_fields}
            
            # Filterlarni qo'shish
            for filter_str in self._filters:
                key, value = filter_str.split("=", 1)
                params[key] = value
            
            # Limit qo'shish
            if self._limit_value:
                params["limit"] = self._limit_value
            
            # Order qo'shish
            if self._order_by:
                params["order"] = self._order_by
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            # Response obyektini yaratish
            result = SupabaseResponse(response.json())
            
            # Filterlarni tozalash
            self._reset()
            
            return result
            
        except Exception as e:
            logger.error(f"Supabase select error: {str(e)}")
            return SupabaseResponse([])
    
    def insert(self, data):
        """INSERT so'rovi"""
        try:
            url = f"{self.url}/rest/v1/{self.table_name}"
            
            # Agar data list bo'lmasa, list qilib o'rash
            if not isinstance(data, list):
                data = [data]
            
            response = requests.post(url, headers=self.headers, json=data)
            response.raise_for_status()
            
            return SupabaseResponse(response.json())
            
        except Exception as e:
            logger.error(f"Supabase insert error: {str(e)}")
            return SupabaseResponse([])
    
    def update(self, data):
        """UPDATE so'rovi"""
        try:
            url = f"{self.url}/rest/v1/{self.table_name}"
            params = {}
            
            # Filterlarni qo'shish
            for filter_str in self._filters:
                key, value = filter_str.split("=", 1)
                params[key] = value
            
            response = requests.patch(url, headers=self.headers, params=params, json=data)
            response.raise_for_status()
            
            result = SupabaseResponse(response.json())
            self._reset()
            
            return result
            
        except Exception as e:
            logger.error(f"Supabase update error: {str(e)}")
            return SupabaseResponse([])
    
    def delete(self):
        """DELETE so'rovi"""
        try:
            url = f"{self.url}/rest/v1/{self.table_name}"
            params = {}
            
            # Filterlarni qo'shish
            for filter_str in self._filters:
                key, value = filter_str.split("=", 1)
                params[key] = value
            
            response = requests.delete(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            result = SupabaseResponse(response.json())
            self._reset()
            
            return result
            
        except Exception as e:
            logger.error(f"Supabase delete error: {str(e)}")
            return SupabaseResponse([])
    
    def _reset(self):
        """Ichki holatni tozalash"""
        self._select_fields = "*"
        self._filters = []
        self._limit_value = None
        self._order_by = None

class SupabaseResponse:
    """Supabase javob obyekti"""
    
    def __init__(self, data):
        self.data = data if isinstance(data, list) else []

# Global client obyekti
supabase_client = SupabaseClient()

def init_database_tables():
    """Ma'lumotlar bazasi jadvallarini yaratish"""
    
    # Jadvallar SQL schemasi
    tables_schema = {
        "users": """
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                user_id BIGINT UNIQUE NOT NULL,
                username VARCHAR(100),
                first_name VARCHAR(100),
                trust_score INTEGER DEFAULT 50,
                total_ads INTEGER DEFAULT 0,
                approved_ads INTEGER DEFAULT 0,
                rejected_ads INTEGER DEFAULT 0,
                warnings INTEGER DEFAULT 0,
                is_banned BOOLEAN DEFAULT FALSE,
                ban_reason TEXT,
                ban_until TIMESTAMP,
                last_ad_time TIMESTAMP,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            );
        """,
        
        "ads": """
            CREATE TABLE IF NOT EXISTS ads (
                id SERIAL PRIMARY KEY,
                ad_id VARCHAR(50) UNIQUE NOT NULL,
                user_id BIGINT NOT NULL,
                original_text TEXT NOT NULL,
                formatted_text TEXT,
                category VARCHAR(50),
                status VARCHAR(20) DEFAULT 'pending',
                rejection_reason TEXT,
                channel_message_id BIGINT,
                content_score INTEGER,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW(),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );
        """,
        
        "moderation_log": """
            CREATE TABLE IF NOT EXISTS moderation_log (
                id SERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL,
                text TEXT,
                status VARCHAR(20),
                reason TEXT,
                timestamp TIMESTAMP DEFAULT NOW()
            );
        """,
        
        "trust_log": """
            CREATE TABLE IF NOT EXISTS trust_log (
                id SERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL,
                old_score INTEGER,
                new_score INTEGER,
                change INTEGER,
                reason TEXT,
                timestamp TIMESTAMP DEFAULT NOW()
            );
        """,
        
        "warnings_log": """
            CREATE TABLE IF NOT EXISTS warnings_log (
                id SERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL,
                reason TEXT NOT NULL,
                warning_number INTEGER,
                timestamp TIMESTAMP DEFAULT NOW()
            );
        """
    }
    
    logger.info("Ma'lumotlar bazasi schemasi tayyor")
    return tables_schema

def test_connection():
    """Bog'lanishni sinab ko'rish"""
    try:
        if supabase_client.is_connected():
            logger.info("✓ Supabase bog'lanishi muvaffaqiyatli")
            return True
        else:
            logger.warning("✗ Supabase bog'lanishi muvaffaqiyatsiz")
            return False
    except Exception as e:
        logger.error(f"Bog'lanish testi xatoligi: {str(e)}")
        return False

if __name__ == "__main__":
    # Test kodlari
    print("Supabase Client testi...")
    
    # Bog'lanishni sinash
    if test_connection():
        print("Bog'lanish muvaffaqiyatli!")
        
        # Test ma'lumot yozish
        try:
            test_data = {
                "user_id": 999999999,
                "username": "test_user",
                "first_name": "Test User",
                "created_at": datetime.now().isoformat()
            }
            
            response = supabase_client.table("users").insert(test_data).execute()
            print(f"Test ma'lumot yozildi: {len(response.data)} qator")
            
        except Exception as e:
            print(f"Test ma'lumot yozishda xatolik: {str(e)}")
            
    else:
        print("Bog'lanish xatoligi!")
    
    # Schema ma'lumotlarini ko'rsatish
    schema = init_database_tables()
    print(f"\nMa'lumotlar bazasi: {len(schema)} jadval")
    for table_name in schema.keys():
        print(f"- {table_name}")
