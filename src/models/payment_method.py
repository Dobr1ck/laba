from dataclasses import dataclass


@dataclass
class PaymentMethod:
    """
    Способ оплаты клиента.
    Может представлять кредитную карту, банковский перевод и др.
    """
    method_name: str

    def validate_payment(self) -> bool:
        """
        Валидирует платеж.
        Для упрощения возвращаем True, но можно реализовать реальную проверку.
        """
        return True

    def to_dict(self):
        """
        Преобразует объект PaymentMethod в словарь для сериализации.
        """
        return {
            'method_name': self.method_name
        }

    @classmethod
    def from_dict(cls, data):
        """
        Создает объект PaymentMethod из словаря.
        """
        return cls(method_name=data['method_name'])