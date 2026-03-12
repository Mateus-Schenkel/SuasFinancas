from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from backend.models import CategoriesModel

def get_categories_by_user(db: Session, user_id: int):
    return (
        db.query(CategoriesModel)
        .filter(CategoriesModel.user_id == user_id)
        .order_by(CategoriesModel.name)
        .all()
    )

def get_category_by_id(db: Session, category_id: int, user_id: int):
    return (
        db.query(CategoriesModel)
        .filter(
            CategoriesModel.id == category_id,
            CategoriesModel.user_id == user_id,
        )
        .first()
    )

def create_category(db: Session, user_id: int, category_data):
    category = CategoriesModel(
        user_id=user_id,
        name=category_data.name,
        type=category_data.type,
    )

    db.add(category)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category with this name already exists",
        )

    db.refresh(category)
    return category

def update_category(db: Session, category: CategoriesModel, update_data):
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(category, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category with this name already exists",
        )

    db.refresh(category)
    return category

def delete_category(db: Session, category: CategoriesModel):
    db.delete(category)
    db.commit()

DEFAULT_CATEGORIES = [
    {"name": "Alimentação", "type": "expense"},
    {"name": "Aluguel", "type": "expense"},
    {"name": "Educação", "type": "expense"},
    {"name": "Freelance", "type": "income"},
    {"name": "Investimentos", "type": "income"},
    {"name": "Lazer", "type": "expense"},
    {"name": "Moradia", "type": "expense"},
    {"name": "Outros Gastos", "type": "expense"},
    {"name": "Outras Receitas", "type": "income"},
    {"name": "Restaurante", "type": "expense"},
    {"name": "Salário", "type": "income"},
    {"name": "Saúde", "type": "expense"},
    {"name": "Transferência Saída", "type": "expense"},
    {"name": "Transferência Entrada", "type": "income"},
    {"name": "Transporte", "type": "expense"},
]

def create_default_categories(db, user_id: int):
    existing = db.query(CategoriesModel).filter(CategoriesModel.user_id == user_id).first()
    if existing:
        return

    categories = [
        CategoriesModel(
            name=cat["name"],
            type=cat["type"],
            user_id=user_id
        )
        for cat in DEFAULT_CATEGORIES
    ]

    db.add_all(categories)
    db.commit()