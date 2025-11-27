"""
Security Module
Handles authentication, authorization, and data protection
"""

import logging
import uuid
from typing import Optional
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

logger = logging.getLogger(__name__)


class SecurityManager:
    """Security and authentication manager"""
    
    def __init__(self):
        # In production, load from environment variables
        self.secret_key = "your-secret-key-change-in-production"  # TODO: Use env var
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    def generate_scan_id(self) -> str:
        """Generate secure random scan ID"""
        return str(uuid.uuid4())
    
    def hash_password(self, password: str) -> str:
        """Hash password"""
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[dict]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None
    
    def sanitize_log_data(self, data: dict) -> dict:
        """Remove PHI from log data"""
        sanitized = data.copy()
        
        # Remove potential PHI fields
        phi_fields = ["name", "email", "phone", "address", "dob", "date_of_birth", "ssn"]
        for field in phi_fields:
            if field in sanitized:
                sanitized[field] = "[REDACTED]"
        
        return sanitized

