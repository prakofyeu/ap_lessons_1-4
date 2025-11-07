"""
===============================================================
📘 ОБЩЕЕ ОПИСАНИЕ КОДА

Этот файл отвечает за настройку базы данных для приложения на FastAPI, 
использующего SQLAlchemy.  
Он создаёт подключение к базе данных, определяет базовый класс для моделей 
и настраивает фабрику сессий для работы с БД.

Основные элементы:

1. **SQLALCHEMY_DATABASE_URL** — строка подключения к базе данных (в данном случае SQLite).
2. **engine** — объект подключения к БД; через него SQLAlchemy отправляет SQL-запросы.
3. **SessionLocal** — фабрика, создающая новые сессии для взаимодействия с базой данных.
4. **Base** — базовый класс, от которого наследуются все ORM-модели (из `models.py`).

SQLite — простая встроенная база данных, 
которая хранится в локальном файле `items.db` и не требует сервера.
===============================================================
"""

# Импортируем нужные классы и функции из SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Строка подключения к базе данных SQLite
# "./items.db" — файл базы данных в текущей директории
SQLALCHEMY_DATABASE_URL = "sqlite:///./items.db"

# Создаём объект движка (engine) для подключения к базе данных
# connect_args нужен для SQLite, чтобы разрешить работу с БД из разных потоков
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}  # обязательный параметр для SQLite
)

# Создаём фабрику сессий — через неё приложение будет обращаться к базе
# autocommit=False — изменения сохраняются только после явного вызова commit()
# autoflush=False — SQLAlchemy не будет автоматически отправлять данные в БД
# bind=engine — связываем с конкретным подключением (engine)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Определяем базовый класс для ORM-моделей
# Все модели будут наследоваться от него
Base = declarative_base()
