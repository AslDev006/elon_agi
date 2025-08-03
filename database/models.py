"""
Database Models
E'lon AGI bot uchun ma'lumotlar bazasi modellari
"""
import logging
from datetime import datetime
from .supabase_client import supabase_client

logger = logging.getLogger(__name__)

def save_user(user_id, username="", first_name=""):
    """Foydalanuvchini bazaga saqlash"""
    try:
        # Avval mavjudligini tekshirish
        existing_user_query = supabase_client.table("users").select("*").eq("user_id", user_id)
        existing_user = existing_user_query.execute()
        
        if existing_user.data:
            # Mavjud foydalanuvchini yangilash
            update_data = {
                "username": username,
                "first_name": first_name,
                "updated_at": datetime.now().isoformat()
            }
            
            update_query = supabase_client.table("users").update(update_data).eq("user_id", user_id)
            response = update_query.execute()
            
            logger.info(f"User updated: {user_id}")
            return existing_user.data[0]
        else:
            # Yangi foydalanuvchi yaratish
            from settings import INITIAL_TRUST_SCORE
            
            new_user = {
                "user_id": user_id,
                "username": username,
                "first_name": first_name,
                "trust_score": INITIAL_TRUST_SCORE,
                "total_ads": 0,
                "approved_ads": 0,
                "rejected_ads": 0,
                "warnings": 0,
                "is_banned": False,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            insert_query = supabase_client.table("users").insert(new_user)
            response = insert_query.execute()
            
            logger.info(f"New user created: {user_id}")
            return response.data[0] if response.data else new_user
            
    except Exception as e:
        logger.error(f"Save user error: {str(e)}")
        # Return a basic user object in case of database issues
        from settings import INITIAL_TRUST_SCORE
        return {
            "user_id": user_id,
            "username": username,
            "first_name": first_name,
            "trust_score": INITIAL_TRUST_SCORE,
            "total_ads": 0,
            "approved_ads": 0,
            "rejected_ads": 0
        }

def save_ad(user_id, ad_id, original_text, formatted_text, category, status, channel_message_id=None):
    """E'lonni bazaga saqlash"""
    try:
        ad_data = {
            "ad_id": ad_id,
            "user_id": user_id,
            "original_text": original_text,
            "formatted_text": formatted_text,
            "category": category,
            "status": status,
            "channel_message_id": channel_message_id,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        # E'lonni saqlash
        response = supabase_client.table("ads")\
            .insert(ad_data)\
            .execute()
        
        # Foydalanuvchi statistikasini yangilash
        update_user_stats(user_id, status)
        
        logger.info(f"Ad saved: {ad_id} - Status: {status}")
        return response.data[0] if response.data else ad_data
        
    except Exception as e:
        logger.error(f"Save ad error: {str(e)}")
        return None

def update_user_stats(user_id, ad_status):
    """Foydalanuvchi statistikasini yangilash"""
    try:
        # Joriy statistikani olish
        user_response = supabase_client.table("users")\
            .select("total_ads, approved_ads, rejected_ads")\
            .eq("user_id", user_id)\
            .execute()
        
        if not user_response.data:
            return False
        
        current_stats = user_response.data[0]
        
        # Yangi statistikani hisoblash
        new_stats = {
            "total_ads": current_stats.get("total_ads", 0) + 1,
            "approved_ads": current_stats.get("approved_ads", 0),
            "rejected_ads": current_stats.get("rejected_ads", 0),
            "last_ad_time": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        if ad_status == "approved":
            new_stats["approved_ads"] += 1
        elif ad_status == "rejected":
            new_stats["rejected_ads"] += 1
        
        # Bazani yangilash
        supabase_client.table("users")\
            .update(new_stats)\
            .eq("user_id", user_id)\
            .execute()
        
        logger.info(f"User stats updated: {user_id} - {ad_status}")
        return True
        
    except Exception as e:
        logger.error(f"Update user stats error: {str(e)}")
        return False

def get_user_stats(user_id):
    """Foydalanuvchi statistikasini olish"""
    try:
        response = supabase_client.table("users")\
            .select("*")\
            .eq("user_id", user_id)\
            .execute()
        
        if response.data:
            user_data = response.data[0]
            
            # Statistika obyektini yaratish
            stats = {
                "user_id": user_id,
                "trust_score": user_data.get("trust_score", 50),
                "total_ads": user_data.get("total_ads", 0),
                "approved_ads": user_data.get("approved_ads", 0),
                "rejected_ads": user_data.get("rejected_ads", 0),
                "warnings": user_data.get("warnings", 0),
                "is_banned": user_data.get("is_banned", False),
                "created_at": user_data.get("created_at", ""),
                "last_ad_time": user_data.get("last_ad_time", "")
            }
            
            # Success rate hisoblash
            if stats["total_ads"] > 0:
                stats["success_rate"] = round((stats["approved_ads"] / stats["total_ads"]) * 100, 1)
            else:
                stats["success_rate"] = 0.0
            
            return stats
        
        return None
        
    except Exception as e:
        logger.error(f"Get user stats error: {str(e)}")
        return None

def get_user_ads(user_id, limit=10, status=None):
    """Foydalanuvchi e'lonlarini olish"""
    try:
        query = supabase_client.table("ads")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("created_at", desc=True)\
            .limit(limit)
        
        if status:
            query = query.eq("status", status)
        
        response = query.execute()
        return response.data
        
    except Exception as e:
        logger.error(f"Get user ads error: {str(e)}")
        return []

def get_ad_by_id(ad_id):
    """E'lonni ID bo'yicha olish"""
    try:
        response = supabase_client.table("ads")\
            .select("*")\
            .eq("ad_id", ad_id)\
            .execute()
        
        return response.data[0] if response.data else None
        
    except Exception as e:
        logger.error(f"Get ad by ID error: {str(e)}")
        return None

def update_ad_status(ad_id, new_status, rejection_reason=None):
    """E'lon statusini yangilash"""
    try:
        update_data = {
            "status": new_status,
            "updated_at": datetime.now().isoformat()
        }
        
        if rejection_reason:
            update_data["rejection_reason"] = rejection_reason
        
        response = supabase_client.table("ads")\
            .update(update_data)\
            .eq("ad_id", ad_id)\
            .execute()
        
        logger.info(f"Ad status updated: {ad_id} -> {new_status}")
        return True
        
    except Exception as e:
        logger.error(f"Update ad status error: {str(e)}")
        return False

def get_recent_ads(limit=50, category=None):
    """So'nggi e'lonlarni olish"""
    try:
        query = supabase_client.table("ads")\
            .select("*, users!inner(username, first_name, trust_score)")\
            .eq("status", "approved")\
            .order("created_at", desc=True)\
            .limit(limit)
        
        if category:
            query = query.eq("category", category)
        
        response = query.execute()
        return response.data
        
    except Exception as e:
        logger.error(f"Get recent ads error: {str(e)}")
        return []

def get_ads_by_category(category, limit=20):
    """Kategoriya bo'yicha e'lonlarni olish"""
    try:
        response = supabase_client.table("ads")\
            .select("*")\
            .eq("category", category)\
            .eq("status", "approved")\
            .order("created_at", desc=True)\
            .limit(limit)\
            .execute()
        
        return response.data
        
    except Exception as e:
        logger.error(f"Get ads by category error: {str(e)}")
        return []

def search_ads(search_term, limit=20):
    """E'lonlarni qidirish"""
    try:
        # Oddiy qidiruv (ilike operatori)
        # Bu yerda to'liq text search qo'shish mumkin
        response = supabase_client.table("ads")\
            .select("*")\
            .eq("status", "approved")\
            .order("created_at", desc=True)\
            .limit(limit)\
            .execute()
        
        # Client tomonida filterlash (basic)
        filtered_ads = []
        search_lower = search_term.lower()
        
        for ad in response.data:
            original_text = ad.get("original_text", "").lower()
            formatted_text = ad.get("formatted_text", "").lower()
            
            if search_lower in original_text or search_lower in formatted_text:
                filtered_ads.append(ad)
        
        return filtered_ads[:limit]
        
    except Exception as e:
        logger.error(f"Search ads error: {str(e)}")
        return []

def get_moderation_logs(user_id=None, limit=100):
    """Moderatsiya loglarini olish"""
    try:
        query = supabase_client.table("moderation_log")\
            .select("*")\
            .order("timestamp", desc=True)\
            .limit(limit)
        
        if user_id:
            query = query.eq("user_id", user_id)
        
        response = query.execute()
        return response.data
        
    except Exception as e:
        logger.error(f"Get moderation logs error: {str(e)}")
        return []

def get_platform_stats():
    """Platforma umumiy statistikasi"""
    try:
        # Foydalanuvchilar soni
        users_response = supabase_client.table("users")\
            .select("id")\
            .execute()
        
        # E'lonlar soni
        ads_response = supabase_client.table("ads")\
            .select("status")\
            .execute()
        
        ads_data = ads_response.data
        
        stats = {
            "total_users": len(users_response.data),
            "total_ads": len(ads_data),
            "approved_ads": len([ad for ad in ads_data if ad["status"] == "approved"]),
            "rejected_ads": len([ad for ad in ads_data if ad["status"] == "rejected"]),
            "pending_ads": len([ad for ad in ads_data if ad["status"] == "pending"])
        }
        
        # Success rate
        if stats["total_ads"] > 0:
            stats["approval_rate"] = round((stats["approved_ads"] / stats["total_ads"]) * 100, 1)
        else:
            stats["approval_rate"] = 0.0
        
        return stats
        
    except Exception as e:
        logger.error(f"Get platform stats error: {str(e)}")
        return None

def cleanup_old_data(days=30):
    """Eski ma'lumotlarni tozalash"""
    try:
        from datetime import timedelta
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        
        # Eski loglarni o'chirish
        supabase_client.table("moderation_log")\
            .delete()\
            .lte("timestamp", cutoff_date)\
            .execute()
        
        supabase_client.table("trust_log")\
            .delete()\
            .lte("timestamp", cutoff_date)\
            .execute()
        
        logger.info(f"Old data cleaned up (older than {days} days)")
        return True
        
    except Exception as e:
        logger.error(f"Cleanup old data error: {str(e)}")
        return False

if __name__ == "__main__":
    # Test funksiyalari
    print("Database Models Test...")
    
    # Test user yaratish
    test_user_id = 123456789
    user = save_user(test_user_id, "test_user", "Test User")
    print(f"User saved: {user}")
    
    # Test e'lon yaratish
    from utils.helpers import generate_ad_id
    ad_id = generate_ad_id()
    ad = save_ad(
        test_user_id,
        ad_id,
        "Test e'lon matni",
        "Formatted test e'lon",
        "test",
        "approved"
    )
    print(f"Ad saved: {ad}")
    
    # Statistikani olish
    stats = get_user_stats(test_user_id)
    print(f"User stats: {stats}")
    
    # Platforma statistikasi
    platform_stats = get_platform_stats()
    print(f"Platform stats: {platform_stats}")
