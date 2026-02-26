from dataclasses import dataclass
from datetime import datetime, timedelta
from .custom_exceptions import PaymentValidationError


@dataclass
class Booking:
    """
    Представляет бронирование конкретного пользователя на определенный объект недвижимости.
    Включает расчёт общей стоимости проживания.
    """
    user: 'User'
    property: 'Property'
    check_in: datetime
    check_out: datetime
    total_cost: float = None

    def calculate_total_cost(self):
        """
        Рассчитывает общую стоимость бронирования исходя из количества ночей и цены объекта.
        """
        days = (self.check_out - self.check_in).days
        self.total_cost = days * self.property.daily_rate

    def process_payment(self):
        """
        Обрабатывает оплату бронирования.
        Использует способ оплаты пользователя.
        """
        if not self.user.payment_method.validate_payment():
            raise PaymentValidationError("Оплата не прошла проверку!")

    def to_dict(self):
        """
        Преобразует объект Booking в словарь для сериализации.
        """
        return {
            'user_username': self.user.username,
            'property_address': self.property.address,
            'check_in': self.check_in.isoformat(),
            'check_out': self.check_out.isoformat(),
            'total_cost': self.total_cost
        }

    @classmethod
    def from_dict(cls, data, users_list, properties_list):
        """
        Создает объект Booking из словаря.

        :param data: Данные бронирования
        :param users_list: Список пользователей для поиска
        :param properties_list: Список объектов для поиска
        """
        # Находим пользователя по username
        user = next((u for u in users_list if u.username == data['user_username']), None)
        # Находим объект по address
        property_obj = next((p for p in properties_list if p.address == data['property_address']), None)

        if user is None or property_obj is None:
            raise ValueError("Не удалось найти пользователя или объект для бронирования")

        booking = cls(
            user=user,
            property=property_obj,
            check_in=datetime.fromisoformat(data['check_in']),
            check_out=datetime.fromisoformat(data['check_out']),
            total_cost=float(data['total_cost'])
        )
        return booking