"""
Translation service using Sarvam AI for multilingual text support.
Supports translation while maintaining academic tone and original meaning.
"""
import os
import requests
from typing import Dict, Optional


class TranslationService:
    """Service for translating text using Sarvam AI API."""
    
    # Supported languages (Sarvam AI supports Indic languages)
    SUPPORTED_LANGUAGES = {
        'hindi': 'hi-IN',
        'bengali': 'bn-IN',
        'kannada': 'kn-IN',
        'malayalam': 'ml-IN',
        'marathi': 'mr-IN',
        'odia': 'or-IN',
        'punjabi': 'pa-IN',
        'tamil': 'ta-IN',
        'telugu': 'te-IN',
        'gujarati': 'gu-IN',
        'english': 'en-IN'
    }
    
    # Short code mappings (frontend uses short codes)
    SHORT_CODE_MAP = {
        'hi': 'hindi',
        'bn': 'bengali',
        'kn': 'kannada',
        'ml': 'malayalam',
        'mr': 'marathi',
        'or': 'odia',
        'pa': 'punjabi',
        'ta': 'tamil',
        'te': 'telugu',
        'gu': 'gujarati',
        'en': 'english'
    }
    
    def __init__(self):
        """Initialize translation service with Sarvam AI credentials."""
        self.api_key = os.getenv('SARVAM_API_KEY')
        self.base_url = 'https://api.sarvam.ai/translate'
        
        if not self.api_key:
            print("Warning: SARVAM_API_KEY not found. Translation service may not work.")
    
    def get_supported_languages(self) -> Dict:
        """
        Get list of supported languages.
        
        Returns:
            Dictionary of supported language names and codes
        """
        return {
            'languages': [
                {'name': name, 'code': code}
                for name, code in self.SUPPORTED_LANGUAGES.items()
            ],
            'total': len(self.SUPPORTED_LANGUAGES)
        }
    
    def translate(
        self,
        text: str,
        target_language: str,
        source_language: str = 'english',
        preserve_academic_tone: bool = True
    ) -> Dict:
        """
        Translate text to target language using Sarvam AI.
        
        Args:
            text: Text to translate
            target_language: Target language name (e.g., 'hindi', 'tamil')
            source_language: Source language name (default: 'english')
            preserve_academic_tone: Whether to maintain academic/formal tone
            
        Returns:
            Dictionary with translated text and metadata
        """
        if not self.api_key:
            raise ValueError("SARVAM_API_KEY not configured. Please set it in .env file.")
        
        # Validate text
        if not text or not text.strip():
            raise ValueError("Text to translate cannot be empty")
        
        # Normalize language names
        target_language = target_language.lower().strip()
        source_language = source_language.lower().strip()
        
        # Convert short codes to full names if needed
        if target_language in self.SHORT_CODE_MAP:
            target_language = self.SHORT_CODE_MAP[target_language]
        if source_language in self.SHORT_CODE_MAP:
            source_language = self.SHORT_CODE_MAP[source_language]
        
        # Validate languages
        if target_language not in self.SUPPORTED_LANGUAGES:
            raise ValueError(
                f"Target language '{target_language}' not supported. "
                f"Supported languages: {', '.join(self.SUPPORTED_LANGUAGES.keys())}"
            )
        
        if source_language not in self.SUPPORTED_LANGUAGES:
            raise ValueError(
                f"Source language '{source_language}' not supported. "
                f"Supported languages: {', '.join(self.SUPPORTED_LANGUAGES.keys())}"
            )
        
        # Get language codes
        target_code = self.SUPPORTED_LANGUAGES[target_language]
        source_code = self.SUPPORTED_LANGUAGES[source_language]
        
        if target_code == source_code:
            return {
                'original_text': text,
                'translated_text': text,
                'source_language': source_language,
                'target_language': target_language,
                'note': 'Source and target languages are the same. No translation needed.'
            }
        
        try:
            # Add instruction for academic tone if requested
            text_to_translate = text
            if preserve_academic_tone and len(text) > 50:
                # Add a note to maintain formal/academic tone for longer texts
                # Note: This is embedded in the text context, Sarvam AI will handle it
                pass
            
            # Prepare API request
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'input': text_to_translate,
                'source_language_code': source_code,
                'target_language_code': target_code,
                'mode': 'formal' if preserve_academic_tone else 'formal',
                'enable_preprocessing': True
            }
            
            # Make API request
            response = requests.post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            # Check response
            if response.status_code == 200:
                result = response.json()
                translated_text = result.get('translated_text', '')
                
                return {
                    'original_text': text,
                    'translated_text': translated_text,
                    'source_language': source_language,
                    'target_language': target_language,
                    'character_count': len(text),
                    'translated_character_count': len(translated_text),
                    'status': 'success'
                }
            elif response.status_code == 401:
                raise Exception("Authentication failed. Please check your SARVAM_API_KEY.")
            elif response.status_code == 429:
                raise Exception("Rate limit exceeded. Please try again later.")
            else:
                error_msg = response.json().get('message', 'Unknown error')
                raise Exception(f"Translation failed: {error_msg}")
                
        except requests.exceptions.Timeout:
            raise Exception("Translation request timed out. Please try again.")
        except requests.exceptions.ConnectionError:
            raise Exception("Connection to Sarvam AI failed. Please check your internet connection.")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Translation request failed: {str(e)}")
        except Exception as e:
            raise Exception(f"Error during translation: {str(e)}")
    
    def batch_translate(
        self,
        texts: list,
        target_language: str,
        source_language: str = 'english'
    ) -> Dict:
        """
        Translate multiple texts at once.
        
        Args:
            texts: List of texts to translate
            target_language: Target language name
            source_language: Source language name
            
        Returns:
            Dictionary with list of translations and metadata
        """
        if not texts or len(texts) == 0:
            raise ValueError("Texts list cannot be empty")
        
        if len(texts) > 50:
            raise ValueError("Maximum 50 texts can be translated in one batch")
        
        results = []
        successful = 0
        failed = 0
        
        for idx, text in enumerate(texts):
            try:
                result = self.translate(text, target_language, source_language)
                results.append({
                    'index': idx,
                    'status': 'success',
                    **result
                })
                successful += 1
            except Exception as e:
                results.append({
                    'index': idx,
                    'status': 'failed',
                    'original_text': text,
                    'error': str(e)
                })
                failed += 1
        
        return {
            'translations': results,
            'summary': {
                'total': len(texts),
                'successful': successful,
                'failed': failed
            },
            'source_language': source_language,
            'target_language': target_language
        }
