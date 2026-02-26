from datetime import datetime
from models.user import User
from models.payment_method import PaymentMethod
from models.property import Property
from models.booking import Booking
from models.database_manager import DatabaseManager
from models.custom_exceptions import DateOverlapError, PaymentValidationError

# Глобальные переменные для текущих данных
current_users = []  # Текущий список пользователей
current_properties = []  # Текущий список объектов недвижимости
current_bookings = []  # Текущий список бронирований
current_data_format = 'json'  # Текущий формат данных по умолчанию


def initialize_data():
    """Инициализирует данные при запуске приложения"""
    global current_users, current_properties, current_bookings, current_data_format

    # Создаем файлы если не существуют
    DatabaseManager._initialize_files()

    # Загружаем данные из формата по умолчанию
    load_data_from_format(current_data_format)

    # Если нет данных, создаем тестовые
    if not current_users and not current_properties:
        create_sample_data()


def create_sample_data():
    """Создает тестовые данные если база пустая"""
    global current_users, current_properties

    credit_card = PaymentMethod(method_name='Кредитная карта')
    ivan = User(username='Иван Петров', email='ivan@example.ru', payment_method=credit_card)
    current_users.append(ivan)

    apartment = Property(address='Москва, Красная площадь, дом 1', daily_rate=3000.0)
    current_properties.append(apartment)

    print("Созданы тестовые данные")


def save_current_data():
    """Сохраняет текущие данные в выбранный формат"""
    try:
        DatabaseManager.save_all_data(current_users, current_properties, current_bookings, current_data_format)
        print(f"Данные сохранены в формате {current_data_format.upper()}")
    except Exception as e:
        print(f"Ошибка при сохранении данных: {e}")


def load_data_from_format(format: str):
    """Загружает данные из указанного формата"""
    global current_users, current_properties, current_bookings, current_data_format

    try:
        data = DatabaseManager.load_all_data(format)
        current_users = data.get('users', [])
        current_properties = data.get('properties', [])
        current_bookings = data.get('bookings', [])
        current_data_format = format
        print(f"Данные загружены из формата {format.upper()}")
        print(
            f"Пользователей: {len(current_users)}, Объектов: {len(current_properties)}, Бронирований: {len(current_bookings)}")
    except Exception as e:
        print(f"Ошибка при загрузке данных: {e}")


def show_menu():
    print(f"\nМеню (Текущий формат: {current_data_format.upper()})")
    print("1. Создать пользователя")
    print("2. Просмотреть всех пользователей")
    print("3. Изменить пользователя")
    print("4. Удалить пользователя")
    print("5. Посмотреть доступные объекты недвижимости")
    print("6. Забронировать объект")
    print("7. Посмотреть все бронирования")
    print("8. Отменить бронь")
    print("9. Управление данными")
    print("10. Выход")


def show_data_management_menu():
    print(f"\n--- Управление данными (Текущий формат: {current_data_format.upper()}) ---")
    print("1. Сохранить данные")
    print("2. Загрузить данные из JSON")
    print("3. Загрузить данные из XML")
    print("4. Переключиться на работу с JSON")
    print("5. Переключиться на работу с XML")
    print("6. Назад в главное меню")


def handle_data_management():
    """Обрабатывает меню управления данными"""
    while True:
        show_data_management_menu()
        choice = input("Ваш выбор: ").strip()

        if choice == '1':
            save_current_data()
        elif choice == '2':
            load_data_from_format('json')
        elif choice == '3':
            load_data_from_format('xml')
        elif choice == '4':
            global current_data_format
            current_data_format = 'json'
            print("Переключено на работу с JSON")
        elif choice == '5':
            current_data_format = 'xml'
            print("Переключено на работу с XML")
        elif choice == '6':
            break
        else:
            print("Неверный выбор. Повторите попытку.")


def create_user():
    username = input("Имя пользователя: ")
    email = input("E-mail пользователя: ")
    payment_method = PaymentMethod(input("Способ оплаты (например, Кредитная карта): "))
    user = User(username=username, email=email, payment_method=payment_method)
    current_users.append(user)
    print(f"Пользователь {username} успешно создан.")


def view_all_users():
    if len(current_users) > 0:
        for idx, user in enumerate(current_users):
            print(
                f"{idx + 1}. Имя: {user.username}, E-mail: {user.email}, Способ оплаты: {user.payment_method.method_name}")
    else:
        print("Нет зарегистрированных пользователей.")


def update_user():
    view_all_users()
    if not current_users:
        return

    try:
        choice = int(input("Выберите номер пользователя для редактирования: "))
        if 1 <= choice <= len(current_users):
            selected_user = current_users[choice - 1]
            updated_username = input(f"Введите новое имя ({selected_user.username}): ") or selected_user.username
            updated_email = input(f"Введите новый E-mail ({selected_user.email}): ") or selected_user.email
            updated_payment_method = input(
                f"Введите новый способ оплаты ({selected_user.payment_method.method_name}): ") or selected_user.payment_method.method_name
            selected_user.username = updated_username
            selected_user.email = updated_email
            selected_user.payment_method.method_name = updated_payment_method
            print("Пользователь успешно обновлён.")
        else:
            print("Неверный выбор пользователя.")
    except ValueError:
        print("Пожалуйста, введите число.")


def delete_user():
    view_all_users()
    if not current_users:
        return

    try:
        choice = int(input("Выберите номер пользователя для удаления: "))
        if 1 <= choice <= len(current_users):
            del current_users[choice - 1]
            print("Пользователь удалён.")
        else:
            print("Неверный выбор пользователя.")
    except ValueError:
        print("Пожалуйста, введите число.")


def view_properties():
    if len(current_properties) > 0:
        for idx, prop in enumerate(current_properties):
            print(f"{idx + 1}. Адрес: {prop.address}, Стоимость за ночь: {prop.daily_rate} руб.")
    else:
        print("Нет доступных объектов недвижимости.")


def view_all_bookings():
    """Показывает все активные бронирования"""
    if len(current_bookings) > 0:
        print("\n--- Все бронирования ---")
        for idx, booking in enumerate(current_bookings, 1):
            print(f"{idx}. Пользователь: {booking.user.username}")
            print(f"   Объект: {booking.property.address}")
            print(f"   Заезд: {booking.check_in.strftime('%Y-%m-%d')}")
            print(f"   Выезд: {booking.check_out.strftime('%Y-%m-%d')}")
            print(f"   Стоимость: {booking.total_cost:.2f} руб.")
            print(f"   Ночей: {(booking.check_out - booking.check_in).days}")
            print("   " + "-" * 40)
    else:
        print("Нет активных бронирований.")


def book_property():
    view_properties()
    if not current_properties:
        return

    try:
        choice = int(input("Выберите номер объекта для бронирования: "))
        if 1 <= choice <= len(current_properties):
            selected_prop = current_properties[choice - 1]
            view_all_users()

            if not current_users:
                print("Нет пользователей для бронирования")
                return

            user_choice = int(input("Выберите номер пользователя для бронирования: "))
            if 1 <= user_choice <= len(current_users):
                selected_user = current_users[user_choice - 1]
                check_in = datetime.strptime(input("Дата вселения (гггг-мм-дд): "), "%Y-%m-%d")
                check_out = datetime.strptime(input("Дата выселения (гггг-мм-дд): "), "%Y-%m-%d")

                try:
                    booking = Booking(user=selected_user, property=selected_prop, check_in=check_in,
                                      check_out=check_out)
                    booking.calculate_total_cost()
                    current_bookings.append(booking)
                    print(f"Бронь успешно создана. Общая сумма: {booking.total_cost:.2f} руб.")
                except DateOverlapError as e:
                    print(f"Ошибка: {e}")
                except PaymentValidationError as e:
                    print(f"Ошибка: {e}")
            else:
                print("Неверный выбор пользователя.")
        else:
            print("Неверный выбор объекта.")
    except ValueError:
        print("Пожалуйста, введите число.")
    except Exception as e:
        print(f"Ошибка при бронировании: {e}")


def cancel_booking():
    """Отменяет выбранное бронирование"""
    if len(current_bookings) > 0:
        view_all_bookings()  # Используем красивый вывод
        try:
            choice = int(input("Выберите номер брони для отмены: "))
            if 1 <= choice <= len(current_bookings):
                canceled_booking = current_bookings[choice - 1]
                del current_bookings[choice - 1]
                print(f"Бронь отменена: {canceled_booking.user.username} - {canceled_booking.property.address}")
            else:
                print("Неверный выбор брони.")
        except ValueError:
            print("Пожалуйста, введите число.")
    else:
        print("Нет активных бронирований.")


def run():
    initialize_data()

    while True:
        show_menu()
        choice = input("Ваш выбор: ").strip()

        if choice == '1':
            create_user()
        elif choice == '2':
            view_all_users()
        elif choice == '3':
            update_user()
        elif choice == '4':
            delete_user()
        elif choice == '5':
            view_properties()
        elif choice == '6':
            book_property()
        elif choice == '7':
            view_all_bookings()
        elif choice == '8':
            cancel_booking()
        elif choice == '9':
            handle_data_management()
        elif choice == '10':
            save_current_data()
            print("Данные сохранены. Выход из программы.")
            break
        else:
            print("Неверный выбор. Повторите попытку.")


if __name__ == '__main__':
    run()