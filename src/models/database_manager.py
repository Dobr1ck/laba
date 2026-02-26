import json
import xml.etree.ElementTree as ET
from typing import Union, List
from pathlib import Path
from datetime import datetime
from src.models.user import User
from src.models.property import Property
from src.models.booking import Booking
from src.models.payment_method import PaymentMethod


class DatabaseManager:
    # Константы для путей к файлам
    DATA_DIR = Path("../data")
    JSON_FILE = DATA_DIR / "data.json"
    XML_FILE = DATA_DIR / "data.xml"

    @staticmethod
    def _ensure_data_dir():
        """Создает папку data если она не существует"""
        DatabaseManager.DATA_DIR.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _initialize_files():
        """Инициализирует файлы с пустыми данными если они не существуют"""
        DatabaseManager._ensure_data_dir()

        # Создаем пустой JSON файл если не существует
        if not DatabaseManager.JSON_FILE.exists():
            empty_data = {'users': [], 'properties': [], 'bookings': []}
            with open(DatabaseManager.JSON_FILE, 'w', encoding='utf-8') as f:
                json.dump(empty_data, f, indent=4, ensure_ascii=False)
            print(f"Создан файл: {DatabaseManager.JSON_FILE}")

        # Создаем пустой XML файл если не существует
        if not DatabaseManager.XML_FILE.exists():
            root = ET.Element('BookingSystem')

            users_elem = ET.SubElement(root, 'Users')
            properties_elem = ET.SubElement(root, 'Properties')
            bookings_elem = ET.SubElement(root, 'Bookings')

            tree = ET.ElementTree(root)
            tree.write(DatabaseManager.XML_FILE, encoding='utf-8', xml_declaration=True)
            print(f"Создан файл: {DatabaseManager.XML_FILE}")

    @staticmethod
    def _serialize_datetime(obj):
        """Вспомогательный метод для сериализации datetime объектов"""
        if isinstance(obj, datetime):
            return obj.isoformat()
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

    @staticmethod
    def save_to_file(data: dict, format: str, file_path: str):
        """
        Сохраняет данные в файл указанного формата (JSON/XML).
        """
        DatabaseManager._ensure_data_dir()

        if format.lower() == 'json':
            # Преобразуем объекты в словари для JSON сериализации
            serialized_data = {
                'users': [user.to_dict() for user in data.get('users', [])],
                'properties': [prop.to_dict() for prop in data.get('properties', [])],
                'bookings': [booking.to_dict() for booking in data.get('bookings', [])]
            }

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(serialized_data, f, indent=4, default=DatabaseManager._serialize_datetime, ensure_ascii=False)

        elif format.lower() == 'xml':
            root = ET.Element('BookingSystem')

            # Пользователи
            users_elem = ET.SubElement(root, 'Users')
            for user in data.get('users', []):
                user_elem = ET.SubElement(users_elem, 'User')
                user_dict = user.to_dict()
                for key, value in user_dict.items():
                    if key == 'payment_method':
                        pm_elem = ET.SubElement(user_elem, 'payment_method')
                        pm_elem.set('method_name', value['method_name'])
                    else:
                        elem = ET.SubElement(user_elem, key)
                        elem.text = str(value)

            # Объекты недвижимости
            properties_elem = ET.SubElement(root, 'Properties')
            for prop in data.get('properties', []):
                prop_elem = ET.SubElement(properties_elem, 'Property')
                prop_dict = prop.to_dict()
                for key, value in prop_dict.items():
                    elem = ET.SubElement(prop_elem, key)
                    elem.text = str(value)

            # Бронирования
            bookings_elem = ET.SubElement(root, 'Bookings')
            for booking in data.get('bookings', []):
                booking_elem = ET.SubElement(bookings_elem, 'Booking')
                booking_dict = booking.to_dict()
                for key, value in booking_dict.items():
                    elem = ET.SubElement(booking_elem, key)
                    elem.text = str(value)

            tree = ET.ElementTree(root)
            tree.write(file_path, encoding='utf-8', xml_declaration=True)
        else:
            raise ValueError("Неподдерживаемый формат файла!")

    @staticmethod
    def load_from_file(file_path: str) -> dict:
        """
        Загружает данные из файла (XML/JSON).
        """
        file_path = Path(file_path)
        if not file_path.exists():
            return {'users': [], 'properties': [], 'bookings': []}

        ext = file_path.suffix.lower()

        if ext == '.json':
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return DatabaseManager._deserialize_json_data(data)

        elif ext == '.xml':
            return DatabaseManager._deserialize_xml_data(file_path)

        else:
            raise ValueError("Неподдерживаемый формат файла!")

    @staticmethod
    def _deserialize_json_data(data: dict) -> dict:
        """Десериализует данные из JSON формата"""
        result = {'users': [], 'properties': [], 'bookings': []}

        try:
            # Восстанавливаем пользователей
            for user_data in data.get('users', []):
                user = User.from_dict(user_data)
                result['users'].append(user)

            # Восстанавливаем объекты недвижимости
            for prop_data in data.get('properties', []):
                property_obj = Property.from_dict(prop_data)
                result['properties'].append(property_obj)

            # Восстанавливаем бронирования (после пользователей и объектов)
            users_list = result['users']
            properties_list = result['properties']

            for booking_data in data.get('bookings', []):
                try:
                    booking = Booking.from_dict(booking_data, users_list, properties_list)
                    result['bookings'].append(booking)
                except (ValueError, KeyError) as e:
                    print(f"Предупреждение: не удалось загрузить бронирование: {e}")
                    continue

        except Exception as e:
            print(f"Ошибка при десериализации JSON: {e}")

        return result

    @staticmethod
    def _deserialize_xml_data(file_path: str) -> dict:
        """Десериализует данные из XML формата"""
        result = {'users': [], 'properties': [], 'bookings': []}

        try:
            tree = ET.parse(file_path)
            root = tree.getroot()

            # Пользователи
            users_elem = root.find('Users')
            if users_elem is not None:
                for user_elem in users_elem.findall('User'):
                    try:
                        username = user_elem.find('username').text
                        email = user_elem.find('email').text
                        payment_method_elem = user_elem.find('payment_method')
                        method_name = payment_method_elem.get('method_name')

                        user_data = {
                            'username': username,
                            'email': email,
                            'payment_method': {'method_name': method_name}
                        }
                        user = User.from_dict(user_data)
                        result['users'].append(user)
                    except Exception as e:
                        print(f"Предупреждение: не удалось загрузить пользователя: {e}")
                        continue

            # Объекты недвижимости
            properties_elem = root.find('Properties')
            if properties_elem is not None:
                for prop_elem in properties_elem.findall('Property'):
                    try:
                        address = prop_elem.find('address').text
                        daily_rate = float(prop_elem.find('daily_rate').text)

                        prop_data = {
                            'address': address,
                            'daily_rate': daily_rate
                        }
                        property_obj = Property.from_dict(prop_data)
                        result['properties'].append(property_obj)
                    except Exception as e:
                        print(f"Предупреждение: не удалось загрузить объект: {e}")
                        continue

            # Бронирования
            users_list = result['users']
            properties_list = result['properties']
            bookings_elem = root.find('Bookings')
            if bookings_elem is not None:
                for booking_elem in bookings_elem.findall('Booking'):
                    try:
                        user_username = booking_elem.find('user_username').text
                        property_address = booking_elem.find('property_address').text
                        check_in = datetime.fromisoformat(booking_elem.find('check_in').text)
                        check_out = datetime.fromisoformat(booking_elem.find('check_out').text)
                        total_cost_elem = booking_elem.find('total_cost')
                        total_cost = float(total_cost_elem.text) if total_cost_elem is not None else 0.0

                        booking_data = {
                            'user_username': user_username,
                            'property_address': property_address,
                            'check_in': check_in.isoformat(),
                            'check_out': check_out.isoformat(),
                            'total_cost': total_cost
                        }
                        booking = Booking.from_dict(booking_data, users_list, properties_list)
                        result['bookings'].append(booking)
                    except Exception as e:
                        print(f"Предупреждение: не удалось загрузить бронирование: {e}")
                        continue

        except Exception as e:
            print(f"Ошибка при десериализации XML: {e}")

        return result

    @staticmethod
    def save_all_data(users: list, properties: list, bookings: list, format: str):
        """Сохраняет все данные в указанном формате"""
        DatabaseManager._ensure_data_dir()

        data = {
            'users': users,
            'properties': properties,
            'bookings': bookings
        }

        if format.lower() == 'json':
            DatabaseManager.save_to_file(data, 'json', DatabaseManager.JSON_FILE)
        elif format.lower() == 'xml':
            DatabaseManager.save_to_file(data, 'xml', DatabaseManager.XML_FILE)
        else:
            raise ValueError("Неподдерживаемый формат!")

    @staticmethod
    def load_all_data(format: str) -> dict:
        """Загружает все данные из указанного формата"""
        DatabaseManager._initialize_files()  # Теперь гарантируем что файлы существуют

        if format.lower() == 'json':
            return DatabaseManager.load_from_file(DatabaseManager.JSON_FILE)
        elif format.lower() == 'xml':
            return DatabaseManager.load_from_file(DatabaseManager.XML_FILE)
        else:
            raise ValueError("Неподдерживаемый формат!")