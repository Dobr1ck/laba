from typing import List
from dataclasses import dataclass, field
from datetime import datetime
from .booking import Booking
from .custom_exceptions import DateOverlapError


@dataclass
class Property:
    """
    Представляет объект недвижимости.
    Имеет информацию о местоположении и цене за ночь.
    Поддерживает проверку доступности и бронирование.
    """
    address: str
    daily_rate: float
    bookings: List[Booking] = field(default_factory=list)

    def __post_init__(self):
        if self.bookings is None:
            self.bookings = []

    def is_available(self, check_in: datetime, check_out: datetime) -> bool:
        """
        Проверяет доступность объекта в указанный промежуток времени.

        :param check_in: Дата вселения
        :param check_out: Дата выселения
        :return: True, если объект доступен, иначе False
        """
        for b in self.bookings:
            if (
                    (b.check_in <= check_in < b.check_out) or
                    (b.check_in < check_out <= b.check_out)
            ):
                return False
        return True

    def book(self, booking: Booking):
        """
        Производит бронирование объекта.

        :param booking: Объект бронирования
        :raises DateOverlapError: если даты пересекаются с предыдущими бронированиями
        """
        if not self.is_available(booking.check_in, booking.check_out):
            raise DateOverlapError("Даты пересекаются с существующими бронированиями!")
        self.bookings.append(booking)

    def to_dict(self):
        """
        Преобразует объект Property в словарь для сериализации.
        """
        return {
            'address': self.address,
            'daily_rate': self.daily_rate
        }

    @classmethod
    def from_dict(cls, data):
        """
        Создает объект Property из словаря.
        """
        return cls(
            address=data['address'],
            daily_rate=float(data['daily_rate'])
        )