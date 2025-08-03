"""
AGI Profil Moduli
Foydalanuvchi profillari va ishonch reytingi boshqaruvi
"""
from datetime import datetime, timedelta
from database.supabase_client import supabase_client
import logging

logger = logging.getLogger(__name__)

def get_user_profile(user_id):
    """Foydalanuvchi profilini olish"""
    try:
        query = supabase_client.table("users").select("*").eq("user_id", user_id)
        response = query.execute()
        
        if response.data:
            return response.data[0]
        else:
            # Yangi foydalanuvchi uchun profil yaratish
            return create_user_profile(user_id)
            
    except Exception as e:
        logger.error(f"Get user profile error: {str(e)}")
        # Return basic profile in case of database issues
        from settings import INITIAL_TRUST_SCORE
        return {
            "user_id": user_id,
            "trust_score": INITIAL_TRUST_SCORE,
            "total_ads": 0,
            "approved_ads": 0,
            "rejected_ads": 0
        }

def create_user_profile(user_id, username="", first_name=""):
    """Yangi foydalanuvchi profili yaratish"""
    try:
        from settings import INITIAL_TRUST_SCORE
        
        new_profile = {
            "user_id": user_id,
            "username": username,
            "first_name": first_name,
            "trust_score": INITIAL_TRUST_SCORE,
            "total_ads": 0,
            "approved_ads": 0,
            "rejected_ads": 0,
            "last_ad_time": None,
            "warnings": 0,
            "is_banned": False,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        response = supabase_client.table("users")\
            .insert(new_profile)\
            .execute()
        
        if response.data:
            return response.data[0]
        
        return new_profile
        
    except Exception as e:
        logger.error(f"Create user profile error: {str(e)}")
        return None

def update_user_trust(user_id, score_change, reason=""):
    """Foydalanuvchi ishonch reytingini yangilash"""
    try:
        from settings import MAX_TRUST_SCORE, MIN_TRUST_SCORE
        
        # Joriy profilni olish
        profile = get_user_profile(user_id)
        if not profile:
            return False
        
        # Yangi reytingni hisoblash
        current_score = profile.get("trust_score", 50)
        new_score = current_score + score_change
        
        # Limitlarni qo'llash
        new_score = max(MIN_TRUST_SCORE, min(MAX_TRUST_SCORE, new_score))
        
        # Bazani yangilash
        update_data = {
            "trust_score": new_score,
            "updated_at": datetime.now().isoformat()
        }
        
        # Reyting o'zgarish logini saqlash
        log_trust_change(user_id, current_score, new_score, score_change, reason)
        
        response = supabase_client.table("users")\
            .update(update_data)\
            .eq("user_id", user_id)\
            .execute()
        
        logger.info(f"User {user_id} trust updated: {current_score} -> {new_score} ({reason})")
        return True
        
    except Exception as e:
        logger.error(f"Update user trust error: {str(e)}")
        return False

def log_trust_change(user_id, old_score, new_score, change, reason):
    """Ishonch reytingi o'zgarishini logga yozish"""
    try:
        log_entry = {
            "user_id": user_id,
            "old_score": old_score,
            "new_score": new_score,
            "change": change,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        }
        
        supabase_client.table("trust_log")\
            .insert(log_entry)\
            .execute()
            
    except Exception as e:
        logger.error(f"Trust log error: {str(e)}")

def check_user_reputation(user_id):
    """Foydalanuvchi obro'sini tekshirish"""
    try:
        profile = get_user_profile(user_id)
        if not profile:
            return {"status": "unknown", "message": "Profil topilmadi"}
        
        trust_score = profile.get("trust_score", 50)
        warnings = profile.get("warnings", 0)
        is_banned = profile.get("is_banned", False)
        
        if is_banned:
            return {"status": "banned", "message": "Foydalanuvchi bloklangan"}
        
        if trust_score < 20:
            return {"status": "very_low", "message": "Juda past ishonch reytingi"}
        elif trust_score < 40:
            return {"status": "low", "message": "Past ishonch reytingi"}
        elif trust_score < 60:
            return {"status": "medium", "message": "O'rtacha ishonch reytingi"}
        elif trust_score < 80:
            return {"status": "good", "message": "Yaxshi ishonch reytingi"}
        else:
            return {"status": "excellent", "message": "A'lo ishonch reytingi"}
            
    except Exception as e:
        logger.error(f"Check reputation error: {str(e)}")
        return {"status": "error", "message": "Tekshirishda xatolik"}

def get_user_activity_stats(user_id, days=30):
    """Foydalanuvchi faoliyat statistikasi"""
    try:
        # Oxirgi N kun davomidagi faoliyat
        start_date = (datetime.now() - timedelta(days=days)).isoformat()
        
        # E'lonlar statistikasi
        ads_response = supabase_client.table("ads")\
            .select("status, created_at")\
            .eq("user_id", user_id)\
            .gte("created_at", start_date)\
            .execute()
        
        ads_data = ads_response.data
        
        stats = {
            "period_days": days,
            "total_ads": len(ads_data),
            "approved_ads": len([ad for ad in ads_data if ad["status"] == "approved"]),
            "rejected_ads": len([ad for ad in ads_data if ad["status"] == "rejected"]),
            "success_rate": 0
        }
        
        if stats["total_ads"] > 0:
            stats["success_rate"] = (stats["approved_ads"] / stats["total_ads"]) * 100
        
        return stats
        
    except Exception as e:
        logger.error(f"Get activity stats error: {str(e)}")
        return None

def apply_warning(user_id, reason):
    """Foydalanuvchiga ogohlantirish berish"""
    try:
        profile = get_user_profile(user_id)
        if not profile:
            return False
        
        current_warnings = profile.get("warnings", 0)
        new_warnings = current_warnings + 1
        
        # 3 ta ogohlantirishdan keyin trust score katta miqdorda kamayadi
        trust_penalty = -10 if new_warnings <= 3 else -20
        
        # Profilni yangilash
        update_data = {
            "warnings": new_warnings,
            "updated_at": datetime.now().isoformat()
        }
        
        # 5 ta ogohlantirishdan keyin vaqtincha bloklash
        if new_warnings >= 5:
            update_data["is_banned"] = True
            update_data["ban_reason"] = f"5 ta ogohlantirish: {reason}"
            update_data["ban_until"] = (datetime.now() + timedelta(days=7)).isoformat()
        
        supabase_client.table("users")\
            .update(update_data)\
            .eq("user_id", user_id)\
            .execute()
        
        # Trust score kamaytirish
        update_user_trust(user_id, trust_penalty, f"Warning: {reason}")
        
        # Ogohlantirish logini saqlash
        warning_log = {
            "user_id": user_id,
            "reason": reason,
            "warning_number": new_warnings,
            "timestamp": datetime.now().isoformat()
        }
        
        supabase_client.table("warnings_log")\
            .insert(warning_log)\
            .execute()
        
        logger.info(f"Warning applied to user {user_id}: {reason} (Total: {new_warnings})")
        return True
        
    except Exception as e:
        logger.error(f"Apply warning error: {str(e)}")
        return False

def check_rate_limit(user_id, max_per_hour=5, max_per_day=20):
    """Rate limiting tekshirish"""
    try:
        now = datetime.now()
        hour_ago = (now - timedelta(hours=1)).isoformat()
        day_ago = (now - timedelta(days=1)).isoformat()
        
        # Soatlik limit tekshirish
        hourly_response = supabase_client.table("ads")\
            .select("id")\
            .eq("user_id", user_id)\
            .gte("created_at", hour_ago)\
            .execute()
        
        if len(hourly_response.data) >= max_per_hour:
            return {
                "allowed": False,
                "reason": f"Soatlik limit ({max_per_hour}) oshdi",
                "retry_after": 3600  # 1 soat
            }
        
        # Kunlik limit tekshirish
        daily_response = supabase_client.table("ads")\
            .select("id")\
            .eq("user_id", user_id)\
            .gte("created_at", day_ago)\
            .execute()
        
        if len(daily_response.data) >= max_per_day:
            return {
                "allowed": False,
                "reason": f"Kunlik limit ({max_per_day}) oshdi",
                "retry_after": 86400  # 1 kun
            }
        
        return {"allowed": True, "reason": ""}
        
    except Exception as e:
        logger.error(f"Rate limit check error: {str(e)}")
        # Xatolik holatida ruxsat berish
        return {"allowed": True, "reason": ""}

def get_user_recommendations(user_id):
    """Foydalanuvchi uchun tavsiyalar"""
    try:
        profile = get_user_profile(user_id)
        stats = get_user_activity_stats(user_id)
        
        if not profile or not stats:
            return []
        
        recommendations = []
        trust_score = profile.get("trust_score", 50)
        success_rate = stats.get("success_rate", 0)
        
        # Trust score asosida tavsiyalar
        if trust_score < 40:
            recommendations.append({
                "type": "trust_improvement",
                "title": "Ishonch reytingini oshiring",
                "description": "Sifatli e'lonlar yuboring va qoidalarga rioya qiling",
                "priority": "high"
            })
        
        # Success rate asosida tavsiyalar
        if success_rate < 50:
            recommendations.append({
                "type": "content_quality",
                "title": "E'lon sifatini yaxshilang",
                "description": "To'liq ma'lumot bering: narx, holat, telefon raqam",
                "priority": "medium"
            })
        
        # Faoliyat asosida tavsiyalar
        if stats["total_ads"] == 0:
            recommendations.append({
                "type": "first_ad",
                "title": "Birinchi e'loningizni yuboring",
                "description": "Botdan foydalanishni boshlang va e'lon joylashtiring",
                "priority": "low"
            })
        
        return recommendations
        
    except Exception as e:
        logger.error(f"Get recommendations error: {str(e)}")
        return []

if __name__ == "__main__":
    # Test funksiyalari
    test_user_id = 123456789
    
    print("Creating test profile...")
    profile = create_user_profile(test_user_id, "test_user", "Test User")
    print(f"Profile: {profile}")
    
    print("\nUpdating trust score...")
    update_user_trust(test_user_id, 10, "Test update")
    
    print("\nChecking reputation...")
    reputation = check_user_reputation(test_user_id)
    print(f"Reputation: {reputation}")
