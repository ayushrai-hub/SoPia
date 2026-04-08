"""
Police SOP Audit System - Configuration
Government-grade compliance audit system for FIR case files
"""
from pydantic_settings import BaseSettings
from typing import List, Dict
import os

class Settings(BaseSettings):
    APP_NAME: str = "Police SOP Compliance Audit System"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = os.getenv("SECRET_KEY", "gov-audit-secure-key-2024")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./police_audit.db")
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE_MB: int = 50
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".txt"]
    EMBEDDING_MODEL: str = "paraphrase-multilingual-MiniLM-L12-v2"
    EXTRACTION_MODEL: str = "gpt-4o"
    EXTRACTION_API_KEY: str = os.getenv("EXTRACTION_API_KEY", "")
    EXTRACTION_MAX_TOKENS: int = 2000
    EXTRACTION_TEMPERATURE: float = 0.0
    DEFAULT_DONE_THRESHOLD: float = 0.75
    DEFAULT_PARTIAL_THRESHOLD: float = 0.50
    AUDIT_LOG_RETENTION_DAYS: int = 2555
    AUDIT_LOG_ENCRYPTION: bool = True
    REQUIRE_HUMAN_REVIEW: bool = True
    HALLUCINATION_CHECK_ENABLED: bool = True

settings = Settings()

class SOPStatus:
    DONE = "done"
    PARTIAL = "partial"
    NOT_DONE = "not_done"
    ICONS = {DONE: "✅", PARTIAL: "⚠", NOT_DONE: "❌"}

class ComplianceStatus:
    COMPLIANT = "Compliant"
    PARTIALLY_COMPLIANT = "Partially Compliant"
    NON_COMPLIANT = "Non-Compliant"
