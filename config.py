import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()  # Load environment variables

class AIConfig:
    def __init__(self):
        # Mode selection
        self.mode = os.getenv('AI_MODE', 'auto')  # auto, online, offline
        
        # Free online endpoints
        self.free_endpoints = [
            {
                'name': 'huggingface',
                'url': 'https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium',
                'token': os.getenv('HF_TOKEN', ''),
                'headers': {'Authorization': f'Bearer {os.getenv("HF_TOKEN", "")}'}
            },
            {
                'name': 'pawankrd',
                'url': 'https://api.pawan.krd/v1/chat/completions',
                'headers': {'Content-Type': 'application/json'},
                'paid': False
            }
        ]
        
        # Local models configuration
        self.local_models = {
            'fast': 'distilgpt2',  # 82M parameters - works on any hardware
            'balanced': 'microsoft/phi-1_5',  # 1.3B - needs 8-bit on MX250
        }
        
        # Generation settings
        self.max_retries = 2
        self.timeout = 30
        self.cache_enabled = True

# Global config instance
ai_config = AIConfig()

# Database configuration (keep your existing)
DB_CONFIG = {
    "host": "localhost",
    "user": "root", 
    "password": "reddy@28",
    "database": "smartedukit_ai"
}

def get_connection():
    try:
        return mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"],
            autocommit=False
        )
    except Error as e:
        print(f"Database connection error: {e}")
        return None