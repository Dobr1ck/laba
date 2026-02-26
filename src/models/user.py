from typing import List
from dataclasses import dataclass, field
from .payment_method import PaymentMethod
from .booking import Booking


@dataclass
class User:
    """
    Представляет пользователя сервиса бронирования.
    Содержит основной профиль пользователя и способ оплаты.
    """
    username: str
    email: str
    payment_method: PaymentMethod
    bookings: List[Booking] = field(default_factory=list)

    def __post_init__(self):
        if not self.bookings:
            self.bookings = []

    def add_booking(self, booking: Booking):
        """
        Добавляет новое бронирование пользователю.

        :param booking: Объект бронирования
        """
        self.bookings.append(booking)

    def remove_booking(self, booking: Booking):
        """
        Удаляет существующее бронирование.

        :param booking: Объект бронирования
        """
        if booking in self.bookings:
            self.bookings.remove(booking)

    def to_dict(self):
        """
        Преобразует объект User в словарь для сериализации.
        """
        return {
            'username': self.username,
            'email': self.email,
            'payment_method': {
                'method_name': self.payment_method.method_name
            }
        }

    @classmethod
    def from_dict(cls, data):
        """
        Создает объект User из словаря.
        """
        payment_method = PaymentMethod(data['payment_method']['method_name'])
        return cls(
            username=data['username'],
            email=data['email'],
            payment_method=payment_method
        )