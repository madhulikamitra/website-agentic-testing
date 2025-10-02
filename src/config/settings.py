"""Configuration management"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv
load_dotenv()
@dataclass
class Config:
    """Application configuration"""
    target_url: str = os.getenv('TARGET_URL', 'https://bsm.org.au/')
    headless: bool = os.getenv('HEADLESS_MODE', 'true').lower() == 'true'
    openai_api_key: str = os.getenv('OPENAI_API_KEY', '')