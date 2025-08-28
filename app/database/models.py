import logging
from urllib.parse import quote
from datetime import datetime
from dotenv import load_dotenv
import enum
from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Integer,
    String, create_engine, Text, Enum
)
from sqlalchemy.orm import (
    declarative_base, relationship, sessionmaker, scoped_session
)
import os

from sqlalchemy import BigInteger

load_dotenv()


DB_USER = os.getenv("DB_USER")
DB_PASSWORD_RAW = os.getenv("DB_PASSWORD")
DB_PASSWORD = quote(DB_PASSWORD_RAW)
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME")

my_db = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(my_db, pool_pre_ping=True)

# === تعریف Base و Session ===
Base = declarative_base()

# ✅ expire_on_commit=True برای جلوگیری از کش‌شدن داده‌ها
SessionFactory = sessionmaker(bind=engine, expire_on_commit=True)
Session = scoped_session(SessionFactory)

def get_session():
    """
    هر بار که این تابع صدا زده شود، یک session جدید باز می‌شود.
    Session جدید، داده‌ها را از کش استفاده نمی‌کند.
    """
    try:
        # اگر session قبلی هنوز باز است، پاکش کن تا کش‌ها خالی شوند
        Session.remove()
        return Session()
    except Exception as e:
        logging.error("Error creating DB session: %s", e, exc_info=True)
        return None
# === Course ===
class Course(Base):
    __tablename__ = 'courses'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    image = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True)
    group_chat_id = Column(BigInteger, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    plans = relationship('Plan', back_populates='course')
    licenses = relationship('License', back_populates='course')
    subscriptions = relationship('Subscription', back_populates='course')
    discount_codes = relationship('DiscountCode', back_populates='course')

# === Plan ===
class Plan(Base):
    __tablename__ = 'plans'

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey('courses.id', ondelete="CASCADE"))
    name = Column(String(255), nullable=False)
    duration = Column(Integer, nullable=True)
    price = Column(Integer, nullable=False)

    course = relationship('Course', back_populates='plans')
    subscriptions = relationship('Subscription', back_populates='plan')
    spots = relationship('PlanSpot', back_populates='plan', cascade='all, delete-orphan')

# === Spot ===
class Spot(Base):
    __tablename__ = 'spots'

    id = Column(Integer, primary_key=True)
    identifier = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(String(500), nullable=True)
    plans = relationship("PlanSpot", back_populates="spot")

# === PlanSpot === (many-to-many between Plan and Spot)
class PlanSpot(Base):
    __tablename__ = 'plan_spots'

    id = Column(Integer, primary_key=True)
    plan_id = Column(Integer, ForeignKey('plans.id', ondelete='CASCADE'))
    spot_id = Column(Integer, ForeignKey('spots.id', ondelete='CASCADE'))

    plan = relationship("Plan", back_populates="spots")
    spot = relationship("Spot", back_populates="plans")

# === User ===
class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(255), unique=True)
    is_admin = Column(Boolean, default=False)
    is_ceo = Column(Boolean, default=False)
    user_name = Column(String(255), default=None)
    first_name = Column(String(255), default=None)
    last_name = Column(String(255), default=None)
    number = Column(String(255), default=None)
    email = Column(String(255), default=None)
    joined_at = Column(DateTime)
    password_hash = Column(String(255), nullable=True)

    licenses = relationship('License', back_populates='user')
    user_used_discount_codes = relationship('UsedDiscountCode', back_populates='user')
    subscriptions = relationship('Subscription', back_populates='user')

# === SubscriptionStatusEnum ===
class SubscriptionStatusEnum(str, enum.Enum):
    ACTIVE = "active"
    RESERVED = "reserved"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

# === Subscription ===
class Subscription(Base):
    __tablename__ = 'subscriptions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(255), ForeignKey('users.user_id', ondelete="CASCADE"))
    course_id = Column(Integer, ForeignKey('courses.id', ondelete="CASCADE"))
    plan_id = Column(Integer, ForeignKey('plans.id', ondelete="CASCADE"))

    start_date = Column(DateTime, nullable=False)
    expiration_date = Column(DateTime, nullable=False)

    status = Column(
        Enum(SubscriptionStatusEnum, name="subscription_status_enum"),
        nullable=False,
        default=SubscriptionStatusEnum.ACTIVE
    )

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="subscriptions")
    course = relationship("Course", back_populates="subscriptions")
    plan = relationship("Plan", back_populates="subscriptions")


# === License ===
class License(Base):
    __tablename__ = 'licenses'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(255), ForeignKey('users.user_id', ondelete="CASCADE"))
    course_id = Column(Integer, ForeignKey('courses.id', ondelete="CASCADE"))
    license_id = Column(String(255))
    license_key = Column(String(255))

    user = relationship("User", back_populates="licenses")
    course = relationship("Course", back_populates="licenses")


class TransactionStatusEnum(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class Transaction(Base):
    __tablename__ = 'transactions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(255), ForeignKey('users.user_id', ondelete="CASCADE"), nullable=False)
    plan_id = Column(Integer, ForeignKey('plans.id', ondelete="CASCADE"), nullable=False)

    image_path = Column(String(500), nullable=True)
    discount_code = Column(String(255), nullable=True)
    discount_amount = Column(Float, nullable=True)

    status = Column(
        Enum(TransactionStatusEnum, name="transaction_status_enum"),
        nullable=False,
        default=TransactionStatusEnum.PENDING
    )
    admin_message_id = Column(Integer, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", backref="transactions")
    plan = relationship("Plan", backref="transactions")


class Setting(Base):
    __tablename__ = 'settings'

    key = Column(String(100), primary_key=True)
    value = Column(Text, nullable=False)



class DiscountTypeEnum(str, enum.Enum):
    CommunityAutomatic = "CommunityAutomatic"
    CommunityMannual = "CommunityMannual"
    PublicAutomatic = "PublicAutomatic"
    PublicMannual = "PublicMannual"

class DiscountCode(Base):
    __tablename__ = 'discount_codes'

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(255), unique=True)
    course_id = Column(Integer, ForeignKey('courses.id', ondelete="CASCADE"))
    discount_amount = Column(Float)
    expiry_date = Column(DateTime)

    type = Column(
        Enum(DiscountTypeEnum, name="discount_type_enum"),
        nullable=False
    )

    user_used_discount_codes = relationship('UsedDiscountCode', back_populates='discount_code')
    course = relationship("Course", back_populates="discount_codes")

# === UsedDiscountCode ===
class UsedDiscountCode(Base):
    __tablename__ = 'user_used_discount_codes'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(255), ForeignKey('users.user_id', ondelete="CASCADE"))
    discount_code_id = Column(Integer, ForeignKey('discount_codes.id', ondelete="CASCADE"))

    user = relationship("User", back_populates="user_used_discount_codes")
    discount_code = relationship("DiscountCode", back_populates="user_used_discount_codes")

# === ساخت جداول در دیتابیس ===
Base.metadata.create_all(engine)