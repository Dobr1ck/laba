class CustomException(Exception):
    """Базовый класс для собственных исключений"""
    pass

class DateOverlapError(CustomException):
    """Ошибка пересечения дат при бронировании"""
    pass

class PaymentValidationError(CustomException):
    """Ошибка валидности платежа"""
    pass