from datetime import date
import datetime
from typing import List, Dict


# Часть A. Функции
# 1. Нормализация email адресов

def normalize_email(email):
    """
    Нормализует email адрес: приводит к нижнему регистру и убирает пробелы
    """
    if not email:
        return ""
    return str(email).lower().strip()


# 2. Сокращенная версия тела письма

def shorten_email_body(body):
    """
    Создает сокращенную версию тела письма (первые 10 символов + "...")
    """
    if not body or not isinstance(body, str):
        return ""

    if len(body) <= 10:
        return body

    return body[:10] + "..."


# 3. Очистка текста письма

def clean_body_text(body: str) -> str:
    """
    Заменяет табы и переводы строк на пробелы.
    """
    return body.replace('\t', ' ').replace('\n', ' ')


# 4. Формирование итогового текста письма

def build_sent_text(email: dict) -> str:
    """
    Формирует текст письма в формате:

    Кому: {to}, от {from}
    Тема: {subject}, дата {date}
    {clean_body}
    """
    # Используем правильные ключи для доступа к данным
    recipient = email.get('recipient', email.get('to', ''))
    sender = email.get('sender', email.get('from', ''))
    subject = email.get('subject', '')
    date_val = email.get('date', email.get('sent_date', ''))
    body = email.get('body', '')

    return f"Кому: {recipient}, от {sender}\nТема: {subject}, дата {date_val}\n{body}"


# 5. Проверка пустоты темы и тела

def check_email_completeness(email_data):
    """
    Проверяет, заполнены ли обязательные поля темы и тела письма

    Returns:
        bool: True если оба поля заполнены, иначе False
    """
    subject = email_data.get('subject', '').strip()
    body = email_data.get('body', '').strip()

    return bool(subject) and bool(body)


# 6. Маска email отправителя

def mask_sender_email(login: str, domain: str) -> str:
    """
    Возвращает маску email: первые 2 символа логина + "***@" + домен.
    """
    return login[:2] + "***@" + domain


# 7. Создать функцию, которая проверит корректности email адресов. Адрес считается корректным, если:
# содержит символ @;
# оканчивается на один из доменов: .com, .ru, .net.

def get_correct_email(email_list: list[str]) -> list[str]:
    """
    Возвращает список корректных email.
    """
    valid_domains = ['.com', '.ru', '.net']
    return [
        email for email in email_list
        if '@' in email and any(email.endswith(domain) for domain in valid_domains)
    ]


# 8. Создание словаря письма

def create_email(sender: str, recipient: str, subject: str, body: str) -> dict:
    """
    Создает словарь email с базовыми полями:
    'sender', 'recipient', 'subject', 'body'
    """
    return {
        'sender': sender,
        'recipient': recipient,
        'subject': subject,
        'body': body
    }


# 9. Добавление даты отправки

def add_send_date(email: dict) -> dict:
    """
    Возвращает email с добавленным ключом email["date"] — текущая дата в формате YYYY-MM-DD.
    """
    email["date"] = date.today().isoformat()
    return email


# 10. Получение логина и домена

def extract_login_domain(address: str) -> tuple[str, str]:
    """
    Возвращает логин и домен отправителя.
    Пример: "user@mail.ru" -> ("user", "mail.ru")
    """
    if '@' in address:
        login, domain = address.split('@', 1)
        return login, domain
    return address, ""


# Часть B. Отправка письма

def prepare_emails_for_sending(recipients: List[str], subject: str, message: str, sender: str) -> List[Dict]:
    # Шаг 1: Проверить, что список получателей не пустой
    if not recipients:
        raise ValueError("Список получателей не может быть пустым")

    # Шаг 2: Проверить корректность email адресов
    def is_valid_email(email):
        """Проверка корректности email"""
        if not email or not isinstance(email, str):
            return False
        email = email.strip().lower()
        return ('@' in email and
                any(email.endswith(domain) for domain in ['.com', '.ru', '.net', '.org']))

    valid_recipients = []
    invalid_recipients = []

    for recipient in recipients:
        if is_valid_email(recipient):
            valid_recipients.append(recipient.strip().lower())
        else:
            invalid_recipients.append(recipient)

    if not valid_recipients:
        raise ValueError("Нет корректных email адресов в списке получателей")

    # Шаг 3: Проверить заполненность темы и тела письма
    if not subject or not subject.strip():
        raise ValueError("Тема письма не может быть пустой")

    if not message or not message.strip():
        raise ValueError("Тело письма не может быть пустым")

    # Шаг 4: Исключить отправку самому себе
    sender_normalized = sender.strip().lower()
    final_recipients = [recipient for recipient in valid_recipients if recipient != sender_normalized]

    if sender_normalized in valid_recipients:
        print(f"Предупреждение: отправитель {sender} исключен из списка получателей")

    if not final_recipients:
        raise ValueError("После исключения самому себе не осталось получателей")

    # Шаг 5: Нормализовать все текстовые данные
    subject_normalized = subject.strip()
    message_normalized = message.strip()

    # Шаг 6: Создать письмо для каждого получателя
    emails = []
    for recipient in final_recipients:
        email_dict = create_email(sender_normalized, recipient, subject_normalized, message_normalized)
        emails.append(email_dict)

    # Шаг 7: Добавить дату отправки
    current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Шаг 8: Замаскировать email отправителя
    def mask_email(email):
        """Маскировка email"""
        if '@' not in email:
            return email
        local, domain = email.split('@', 1)
        return f"{local[:2]}***@{domain}"

    masked_sender = mask_email(sender)

    # Шаг 9: Создать короткую версию тела письма
    def shorten_body(body, max_length=50):
        """Создание короткой версии тела письма"""
        if not body:
            return ""
        body = body.strip()
        if len(body) <= max_length:
            return body
        return body[:max_length] + "..."

    short_message = shorten_body(message_normalized)

    # Шаг 10: Сформировать итоговый текст письма
    prepared_emails = []

    for email in emails:
        recipient = email['recipient']
        email_data = {
            'to': recipient,
            'from': sender_normalized,
            'from_masked': masked_sender,
            'subject': subject_normalized,
            'body': message_normalized,
            'body_short': short_message,
            'sent_date': current_date,
            'status': 'ready_to_send',
            'email_text': f"""
Кому: {recipient}
От: {masked_sender}
Тема: {subject_normalized}
Дата: {current_date}

{message_normalized}

---
Это письмо было подготовлено для отправки.
"""
        }
        prepared_emails.append(email_data)

    return prepared_emails


# Тестирование
test_emails = [
    # Корректные адреса
    "user@gmail.com",
    "admin@company.ru",
    "test_123@service.net",
    "Example.User@domain.com",
    "default@study.com",
    " hello@corp.ru ",
    "user@site.NET",
    "user@domain.coM",
    "user.name@domain.ru",
    # Некорректные адреса
    "usergmail.com",  # нет @
    "user@domain",  # нет домена верхнего уровня
    "user@domain.org",  # .org не входит в допустимые домены функции
    "@mail.ru",  # нет логина
    "name@.com",  # нет домена
    "name@domain.comm",  # неверный домен
    "",  # пустая строка
    " ",  # только пробел
]

result = prepare_emails_for_sending(
    recipients=test_emails,
    subject="Important Update",
    message="Dear user,\n\nPlease be informed about the latest updates to our service.\n\nBest regards,\nSupport Team",
    sender="test@test.com"
)

print(f"Подготовлено {len(result)} писем для отправки:")
for i, email in enumerate(result[:9], 1):
    print(f"\nПисьмо {i}:")
    print(f"Получатель: {email['to']}")
    print(f"От: {email['from']}")
    print(f"Тема: {email['subject']}")
    print(f"Сообщение: {email['body']}")
    print(f"Дата: {email['sent_date']}")
    print(f"Статус: {email['status']}")

    print("-" * 50)

