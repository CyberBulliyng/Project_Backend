# app/exceptions.py
from fastapi import HTTPException

class BusinessRuleViolation(HTTPException):
    """Ошибка бизнес-правила (например, «книга уже в корзине», «недостаточно на складе»)"""
    def __init__(self, detail: str):
        super().__init__(status_code=400, detail=detail)


class InvalidStateTransition(HTTPException):
    """Нельзя перевести заказ в этот статус"""
    def __init__(self, detail: str):
        super().__init__(status_code=400, detail=detail)