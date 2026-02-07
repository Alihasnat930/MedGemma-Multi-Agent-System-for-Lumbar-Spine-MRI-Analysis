"""
Configuration for MedGemma Agent System
Loads API keys and settings from environment variables
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file - try multiple locations
env_paths = [
    Path(__file__).parent / '.env',  # agents/.env
    Path(__file__).parent.parent / '.env',  # backend/.env
    Path.cwd() / '.env',  # current directory
]

for env_path in env_paths:
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
        print(f"[OK] Loaded config from: {env_path}")
        break
else:
    # Try loading without specific path
    load_dotenv()


class Config:
    """Configuration settings for MedGemma integration"""
    
    # Google AI API Key (for Google provider)
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY', '')
    
    # Alternative: Vertex AI settings
    GOOGLE_CLOUD_PROJECT = os.getenv('GOOGLE_CLOUD_PROJECT', '')
    GOOGLE_APPLICATION_CREDENTIALS = os.getenv('GOOGLE_APPLICATION_CREDENTIALS', '')
    
    # Hugging Face Token (for Hugging Face provider)
    HUGGINGFACE_TOKEN = os.getenv('HUGGINGFACE_TOKEN', '')
    
    # MedGemma Provider: 'google' or 'huggingface'
    MEDGEMMA_PROVIDER = os.getenv('MEDGEMMA_PROVIDER', 'huggingface')
    
    # MedGemma Model Settings
    MEDGEMMA_MODEL = os.getenv('MEDGEMMA_MODEL', 'google/medgemma-1.5-4b-it')
    MEDGEMMA_TEMPERATURE = float(os.getenv('MEDGEMMA_TEMPERATURE', '0.3'))
    MEDGEMMA_MAX_OUTPUT_TOKENS = int(os.getenv('MEDGEMMA_MAX_OUTPUT_TOKENS', '2048'))
    MEDGEMMA_USE_REAL_API = os.getenv('MEDGEMMA_USE_REAL_API', 'false').lower() == 'true'
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./app.db')
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # API Settings
    API_HOST = os.getenv('API_HOST', '0.0.0.0')
    API_PORT = int(os.getenv('API_PORT', '8001'))
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    @classmethod
    def is_medgemma_configured(cls) -> bool:
        """Check if MedGemma is properly configured"""
        if cls.MEDGEMMA_PROVIDER == 'huggingface':
            return bool(cls.HUGGINGFACE_TOKEN)
        elif cls.MEDGEMMA_PROVIDER == 'google':
            return bool(cls.GOOGLE_API_KEY) or bool(cls.GOOGLE_CLOUD_PROJECT)
        return False
    
    @classmethod
    def validate_config(cls) -> dict:
        """Validate configuration and return status"""
        status = {
            'medgemma_enabled': cls.MEDGEMMA_USE_REAL_API,
            'provider': cls.MEDGEMMA_PROVIDER,
            'model': cls.MEDGEMMA_MODEL,
            'ready': False
        }
        
        if cls.MEDGEMMA_PROVIDER == 'huggingface':
            status['huggingface_token_configured'] = bool(cls.HUGGINGFACE_TOKEN)
            if cls.MEDGEMMA_USE_REAL_API:
                if cls.HUGGINGFACE_TOKEN:
                    status['ready'] = True
                else:
                    status['error'] = 'Hugging Face token required. Run: huggingface-cli login'
            else:
                status['ready'] = True
                status['mode'] = 'simulation'
                
        elif cls.MEDGEMMA_PROVIDER == 'google':
            status['api_key_configured'] = bool(cls.GOOGLE_API_KEY)
            status['vertex_ai_configured'] = bool(cls.GOOGLE_CLOUD_PROJECT)
            if cls.MEDGEMMA_USE_REAL_API:
                if cls.GOOGLE_API_KEY or cls.GOOGLE_CLOUD_PROJECT:
                    status['ready'] = True
                else:
                    status['error'] = 'Google API key required'
            else:
                status['ready'] = True
                status['mode'] = 'simulation'
        else:
            status['error'] = f'Invalid provider: {cls.MEDGEMMA_PROVIDER}'
        
        return status


# Singleton instance
config = Config()


if __name__ == "__main__":
    """Test configuration"""
    import json
    validation = Config.validate_config()
    print(json.dumps(validation, indent=2))
    
    if validation['ready']:
        print("\n[OK] Configuration is valid")
    else:
        print("\n[ERROR] Configuration error:", validation.get('error'))
