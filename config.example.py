"""
Example configuration file for the interview parser.
Copy this file to config.py and configure your settings.
"""

import os
from typing import Optional

# OpenAI API Configuration
# IMPORTANTE: Configura tu API key aquí o como variable de entorno
OPENAI_API_KEY = "tu_api_key_aqui"  # Reemplaza con tu API key real

# Parser Configuration
DEFAULT_MODEL = "gpt-5-mini-2025-08-07"
DEFAULT_CONCURRENT = True

# File paths
TRANSCRIPTS_DIR = "transcripts"
OUTPUTS_DIR = "outputs"
INTERVIEW_GUIDE_FILE = "interviewguide.json"

def get_openai_api_key():
    """Obtiene la API key de OpenAI desde variables de entorno o configuración local"""
    return os.getenv('OPENAI_API_KEY', OPENAI_API_KEY)

def get_model():
    """Obtiene el modelo por defecto"""
    return os.getenv('OPENAI_MODEL', DEFAULT_MODEL)

def get_concurrent():
    """Obtiene la configuración de concurrencia por defecto"""
    return os.getenv('OPENAI_CONCURRENT', str(DEFAULT_CONCURRENT)).lower() == 'true'

# Parser Configuration
MAX_CONTEXT_LINES: int = 6  # Maximum lines around matches for context
MAX_EVIDENCE_ITEMS: int = 5  # Maximum evidence items per response
MAX_BULLETS: int = 7  # Maximum bullet points per response
MAX_TOKENS: int = 9000  # Maximum tokens for OpenAI responses

# Timestamp Configuration
TIMESTAMP_PATTERN: str = r'^\s*(\d{1,2}):(\d{2})\s*-\s*(.+)$'
DEFAULT_BASE_HOUR: int = 0  # Base hour for timestamp normalization

# File Configuration
SUPPORTED_ENCODINGS: list = ['utf-8', 'latin-1', 'cp1252']
MAX_FILE_SIZE_MB: int = 50  # Maximum file size in MB
