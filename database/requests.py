from database.models import User, DailyLog, WorkoutLog, Product, async_session
from sqlalchemy import select, update, delete, func
from datetime import date
from sqlalchemy import func


#РОБОТА З КОРИСТУВАЧЕМ (CRUD)

async def set_user(tg_id, name):
    """Створює нового користувача, якщо його ще немає в базі"""
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))

        if not user:
            session.add(User(tg_id=tg_id, name=name))
            await session.commit()


async def get_user(tg_id):
    """Отримує всі дані профілю користувача"""
    async with async_session() as session:
        return await session.scalar(select(User).where(User.tg_id == tg_id))


async def update_user_profile(tg_id, data):
    """Оновлює параметри тіла та рівень активності"""
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if user:
            user.gender = data['gender']
            user.age = data['age']
            user.height = data['height']
            user.weight = data['weight']
            user.activity_level = data['activity_level']
            await session.commit()


async def update_user_name(tg_id, new_name):
    """Оновлює тільки ім'я (з налаштувань)"""
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tg_id))
        if user:
            user.name = new_name
            await session.commit()


async def delete_user_complete(tg_id):
    """Повне видалення користувача та всієї його історії"""
    async with async_session() as session:
        await session.execute(delete(DailyLog).where(DailyLog.tg_id == tg_id))
        await session.execute(delete(WorkoutLog).where(WorkoutLog.tg_id == tg_id))
        await session.execute(delete(User).where(User.tg_id == tg_id))
        await session.commit()


#ХАРЧУВАННЯ ТА ДОВІДНИК ПРОДУКТІВ

async def get_product_by_name(name_query: str):
    async with async_session() as session:
        # Прибираємо зайві пробіли
        search_text = name_query.strip()
        result = await session.execute(
            select(Product).where(
                (Product.name.like(f"%{search_text}%")) |
                (Product.name.like(f"%{search_text.lower()}%")) |
                (Product.name.like(f"%{search_text.capitalize()}%"))
            )
        )
        return result.scalars().first()

async def add_food_log(tg_id, name, calories):
    async with async_session() as session:
        session.add(DailyLog(
            tg_id=tg_id,
            product_name=name,
            calories=calories
        ))
        await session.commit()


async def get_today_calories(tg_id):
    """Рахує суму калорій, спожитих за сьогодні"""
    async with async_session() as session:
        result = await session.execute(
            select(func.sum(DailyLog.calories)).where(
                DailyLog.tg_id == tg_id,
                func.date(DailyLog.date) == date.today()
            )
        )
        res = result.scalar()
        return res if res else 0


async def get_today_logs(tg_id):
    """Отримує список усіх страв за сьогодні для редагування"""
    async with async_session() as session:
        result = await session.execute(
            select(DailyLog).where(
                DailyLog.tg_id == tg_id,
                func.date(DailyLog.date) == date.today()
            )
        )
        return result.scalars().all()


async def delete_log(log_id, tg_id):
    """Видаляє один конкретний запис їжі"""
    async with async_session() as session:
        await session.execute(
            delete(DailyLog).where(DailyLog.id == log_id, DailyLog.tg_id == tg_id)
        )
        await session.commit()


#ТРЕНУВАННЯ

async def add_workout_log(tg_id, workout_type, difficulty, calories_burned):
    """Записує дані про завершене тренування"""
    async with async_session() as session:
        session.add(WorkoutLog(
            tg_id=tg_id,
            workout_type=workout_type,
            difficulty=difficulty,
            calories_burned=calories_burned
        ))
        await session.commit()


async def get_today_burned(tg_id):
    """Рахує суму калорій, спалених на тренуваннях за сьогодні"""
    async with async_session() as session:
        result = await session.execute(
            select(func.sum(WorkoutLog.calories_burned)).where(
                WorkoutLog.tg_id == tg_id,
                func.date(WorkoutLog.date) == date.today()
            )
        )
        res = result.scalar()
        return res if res else 0