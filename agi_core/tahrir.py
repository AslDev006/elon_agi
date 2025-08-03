"""
AGI Text Editor - Advanced AI Text Enhancement
Intelligent text formatting, grammar correction, and professional styling
"""
import re
import logging

logger = logging.getLogger(__name__)

class TextEditor:
    """Advanced AI text editing and enhancement"""
    
    def __init__(self):
        # Common spelling corrections
        self.corrections = {
            'sotaman': 'sotaman',
            'sotiladi': 'sotiladi', 
            'arzon': 'arzon',
            'yaxshi': 'yaxshi',
            'holat': 'holat',
            'yangi': 'yangi',
            'ishlatilgan': 'ishlatilgan',
            'telefon': 'telefon',
            'raqam': 'raqam',
            'bog\'lanish': 'bog\'lanish',
            'kafolat': 'kafolat',
            'garantiya': 'garantiya'
        }
        
        # Professional phrases
        self.professional_phrases = {
            'sotaman': '🔥 Sotiladi',
            'arzon': '💎 Ajoyib narxda',
            'yaxshi holatda': '✨ Yaxshi holatda',
            'yangi': '🆕 Yangi',
            'kafolatli': '✅ Kafolatli'
        }

    def enhance_text(self, text: str, category: str = "boshqa") -> str:
        """Enhance text with AI intelligence"""
        # Basic cleanup
        enhanced = self._clean_text(text)
        
        # Apply spelling corrections
        enhanced = self._apply_corrections(enhanced)
        
        # Add professional styling
        enhanced = self._add_professional_styling(enhanced, category)
        
        # Format structure
        enhanced = self._format_structure(enhanced)
        
        return enhanced

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Fix common punctuation issues
        text = re.sub(r'\s+([,.!?])', r'\1', text)
        text = re.sub(r'([.!?])\s*([.!?])+', r'\1', text)
        
        # Capitalize first letter
        if text and text[0].islower():
            text = text[0].upper() + text[1:]
        
        return text

    def _apply_corrections(self, text: str) -> str:
        """Apply spelling and grammar corrections"""
        words = text.split()
        corrected_words = []
        
        for word in words:
            # Check for corrections
            word_lower = word.lower()
            if word_lower in self.corrections:
                corrected_words.append(self.corrections[word_lower])
            else:
                corrected_words.append(word)
        
        return ' '.join(corrected_words)

    def _add_professional_styling(self, text: str, category: str) -> str:
        """Add professional styling based on category"""
        # Apply professional phrases
        for old, new in self.professional_phrases.items():
            text = re.sub(r'\b' + re.escape(old) + r'\b', new, text, flags=re.IGNORECASE)
        
        # Category-specific enhancements
        if category == "texnika":
            text = self._enhance_tech_ad(text)
        elif category == "transport":
            text = self._enhance_transport_ad(text)
        elif category == "kiyim":
            text = self._enhance_fashion_ad(text)
        
        return text

    def _enhance_tech_ad(self, text: str) -> str:
        """Enhance technology advertisements"""
        # Add tech emojis
        replacements = {
            r'\b(iPhone|iphone)\b': '📱 iPhone',
            r'\b(Samsung)\b': '📱 Samsung', 
            r'\b(laptop|noutbuk)\b': '💻 Laptop',
            r'\b(kompyuter|PC)\b': '🖥️ Kompyuter',
            r'\b(GB|gb)\b': 'GB',
            r'\b(\d+)\s*(GB|gb)\b': r'\1GB'
        }
        
        for pattern, replacement in replacements.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        
        return text

    def _enhance_transport_ad(self, text: str) -> str:
        """Enhance transport advertisements"""
        replacements = {
            r'\b(moshina|mashina)\b': '🚗 Mashina',
            r'\b(moto)\b': '🏍️ Moto',
            r'\b(velosiped)\b': '🚴 Velosiped',
            r'\b(\d{4})\s*(yil|y)\b': r'\1-yil'
        }
        
        for pattern, replacement in replacements.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        
        return text

    def _enhance_fashion_ad(self, text: str) -> str:
        """Enhance fashion advertisements"""
        replacements = {
            r'\b(kiyim)\b': '👕 Kiyim',
            r'\b(oyoq kiyim|poyabzal)\b': '👟 Oyoq kiyim',
            r'\b(sumka)\b': '👜 Sumka',
            r'\b(soat)\b': '⌚ Soat'
        }
        
        for pattern, replacement in replacements.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        
        return text

    def _format_structure(self, text: str) -> str:
        """Format text structure professionally"""
        # Ensure proper sentence ending
        if text and not text.endswith(('.', '!', '?')):
            text += '.'
        
        # Add spacing after punctuation
        text = re.sub(r'([.!?])([A-Za-z])', r'\1 \2', text)
        
        return text

    def suggest_improvements(self, text: str) -> list:
        """Suggest text improvements"""
        suggestions = []
        
        # Check for missing emojis
        if not re.search(r'[📱💻🚗👕💰📞]', text):
            suggestions.append("Emoji qo'shish matnni jozibador qiladi")
        
        # Check text length
        if len(text) < 20:
            suggestions.append("Batafsil ma'lumot qo'shing")
        elif len(text) > 500:
            suggestions.append("Matnni qisqartiring")
        
        # Check for key information
        if not re.search(r'\d+', text):
            suggestions.append("Raqamli ma'lumot (narx, hajm) qo'shing")
        
        return suggestions

# Global editor instance
text_editor = TextEditor()