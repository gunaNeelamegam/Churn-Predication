from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from sqlalchemy.orm import Session
import hashlib
import secrets

from app.core.config import settings
from app.models.user import User
from app.schemas.user import TokenData,UserInDB

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password using SHA-256 with salt."""
    try:
        # Extract salt and hash from stored value
        if '$' not in hashed_password:
            return False
        salt, stored_hash = hashed_password.split('$')
        # Hash the provided password with the salt
        computed_hash = hashlib.sha256((salt + plain_password).encode()).hexdigest()
        return secrets.compare_digest(computed_hash, stored_hash)
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    """Hash password using SHA-256 with salt."""
    # Truncate if too long
    if len(password.encode('utf-8')) > 72:
        password = password[:72]
    # Generate a random salt
    salt = secrets.token_hex(16)
    # Hash password with salt
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    # Return salt$hash
    return f"{salt}${hashed}"

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """Authenticate user."""
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    
    if verify_password(password, user.hashed_password):
        return user
    
    return None

def get_user(db: Session, email: str) -> Optional[User]:
    """Get user by email."""
    return db.query(User).filter(User.email == email).first()

def create_user(db: Session, email: str, password: str, name: str = None, is_admin: bool = False) -> User:
    """Create new user."""
    hashed_password = get_password_hash(password)
    user = User(
        email=email,
        name=name or email.split('@')[0],
        hashed_password=hashed_password,
        is_admin=is_admin
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def init_admin_user(db: Session):
    """Initialize admin user if not exists."""
    admin_email = "admin@example.com"
    admin_password = "admin123"
    
    admin = get_user(db, admin_email)
    if not admin:
        # Create admin
        admin = create_user(
            db=db,
            email=admin_email,
            password=admin_password,
            name="Admin",
            is_admin=True
        )
        print(f"✅ Admin user created: {admin_email}")

def get_current_user():
    print("GET CURRENT USER STUB")
    return UserInDB(id=1, email="admin@example.com", is_admin=True)