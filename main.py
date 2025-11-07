"""
===============================================================
📘 ОБЩЕЕ ОПИСАНИЕ КОДА

Этот код реализует простое веб-приложение на FastAPI, 
которое управляет списком товаров (items) с помощью базы данных SQLAlchemy.  
Приложение поддерживает следующие функции:

1. **Просмотр списка товаров** — главная страница ("/") выводит все товары из БД.
2. **Добавление нового товара** — POST-запрос на "/items/" с данными формы (name, price, description).
3. **Удаление товара** — POST-запрос на "/items/{item_id}/delete".
4. **Обновление цены товара** — POST-запрос на "/items/{item_id}/update".
5. **Отображение HTML-страниц** происходит через шаблоны Jinja2, 
   а статические файлы (CSS, JS, изображения) обслуживаются из папки `/static`.

Файлы `models.py` и `schemas.py` содержат SQLAlchemy-модели и Pydantic-схемы соответственно.
База данных создаётся при запуске приложения (если её ещё нет).
===============================================================
"""

# Импортируем необходимые модули FastAPI и SQLAlchemy
from fastapi import FastAPI, HTTPException, Depends, Form, Request
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

# Импортируем настройки базы данных и модели
from database import SessionLocal, engine, Base
import models, schemas

# Создаём все таблицы в базе данных (если они ещё не существуют)
Base.metadata.create_all(bind=engine)

# Инициализируем объект приложения FastAPI
app = FastAPI()

# Подключаем папку "static" для обслуживания статических файлов (CSS, JS, изображения)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Настраиваем Jinja2 для работы с HTML-шаблонами из папки "templates"
templates = Jinja2Templates(directory="templates")

# Функция-зависимость для получения сессии базы данных
# Используется в каждом эндпоинте, где нужно работать с БД
def get_db():
    db = SessionLocal()  # создаём новую сессию
    try:
        yield db  # возвращаем объект сессии
    finally:
        db.close()  # закрываем сессию после завершения запроса


# Эндпоинт для создания нового товара
@app.post("/items/")
def create_item(
    name: str = Form(...),           # имя товара (обязательное поле формы)
    price: float = Form(...),        # цена товара (обязательное поле формы)
    description: str = Form(None),   # описание товара (необязательное поле)
    db: Session = Depends(get_db)    # зависимость для подключения к базе данных
):
    # Создаём объект модели на основе полученных данных
    db_item = models.Item(
        name=name,
        price=price,
        description=description
    )
    # Добавляем объект в сессию
    db.add(db_item)
    # Сохраняем изменения в базе данных
    db.commit()
    # Обновляем объект, чтобы получить ID и актуальные данные
    db.refresh(db_item)
    # После успешного создания товара — перенаправляем на главную страницу
    return RedirectResponse("/", status_code=303)


# Эндпоинт для отображения списка товаров на главной странице
@app.get("/")
def get_items(request: Request, db: Session = Depends(get_db)):
    # Извлекаем все товары из базы данных
    items = db.query(models.Item).all()
    # Передаём данные в шаблон index.html
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "items": items}
    )


# Эндпоинт для удаления товара по ID
@app.post("/items/{item_id}/delete")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    # Ищем товар по его идентификатору
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    # Если товар найден — удаляем его
    if item:
        db.delete(item)
        db.commit()
    # После удаления — возвращаемся на главную страницу
    return RedirectResponse("/", status_code=303)


# Эндпоинт для обновления цены товара
@app.post("/items/{item_id}/update")
def update_item(
    item_id: int,
    price: float = Form(...),           # новая цена товара
    db: Session = Depends(get_db)
):
    # Ищем товар в базе по ID
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    # Если найден — обновляем цену
    if item:
        item.price = price
        db.commit()
    # Возвращаемся на главную страницу
    return RedirectResponse("/", status_code=303)
