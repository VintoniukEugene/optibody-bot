from sqlalchemy import BigInteger, String, Float, Integer, ForeignKey, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine
from datetime import datetime
from config import DB_URL
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer


engine = create_async_engine(url=DB_URL, echo=True)
async_session = async_sessionmaker(engine)

class Base(AsyncAttrs, DeclarativeBase):
    pass

# 1.Таблиця користувачів
class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id = mapped_column(BigInteger, unique=True)
    name: Mapped[str] = mapped_column(String(50))
    age: Mapped[int] = mapped_column(Integer, nullable=True)
    height: Mapped[float] = mapped_column(Float, nullable=True)
    weight: Mapped[float] = mapped_column(Float, nullable=True)
    gender: Mapped[str] = mapped_column(String(10), nullable=True)
    activity_level: Mapped[float] = mapped_column(Float, nullable=True)

# 2.Таблиця щоденника харчування
class DailyLog(Base):
    __tablename__ = 'daily_logs'

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id = mapped_column(BigInteger, ForeignKey('users.tg_id'))
    product_name: Mapped[str] = mapped_column(String(100))
    calories: Mapped[int] = mapped_column(Integer)
    date: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

# 3.Щоденник тренувань
class WorkoutLog(Base):
    __tablename__ = 'workout_logs'

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id = mapped_column(BigInteger, ForeignKey('users.tg_id'))
    workout_type: Mapped[str] = mapped_column(String(50)) # Силові, Кардіо тощо
    difficulty: Mapped[str] = mapped_column(String(20))   # Легко, Середньо...
    calories_burned: Mapped[int] = mapped_column(Integer) # Спалені калорії
    date: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

# Функція створення таблиць
async def async_main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

class Product(Base):
    __tablename__ = 'products'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    calories_per_100g: Mapped[int] = mapped_column(Integer)