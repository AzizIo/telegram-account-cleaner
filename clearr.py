import asyncio
from telethon import TelegramClient
from telethon.errors import FloodWaitError, RPCError
import os

API_ID = ''
API_HASH = ''

SESSIONS_DIR = 'Sessions'
if not os.path.exists(SESSIONS_DIR):
    os.makedirs(SESSIONS_DIR)


def set_console_title(new_title):
    ctypes.windll.kernel32.SetConsoleTitleW(new_title)


def print_success(message):
    print(f"{Fore.GREEN}{message}{Style.RESET_ALL}")


def print_error(message):
    print(f"{Fore.RED}{message}{Style.RESET_ALL}")


def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')

async def connect_account():
    print("Настройки аккаунта")
    print("[1] Подключить новый аккаунт")
    print("[2] Выбрать существующую сессию")

    choice = input("Ваш выбор: ").strip()
    client = None
    account_name = None

    if choice == '1':
        phone = input("Введите номер телефона: ")
        session_file = os.path.join(SESSIONS_DIR, f"{phone}.session")

        client = TelegramClient(
            session_file,
            API_ID,
            API_HASH,
            device_model='Desktop',
            system_version='Windows 10',
            app_version='4.7.3 x64',
            lang_code='en',
            system_lang_code='en-US'
        )

        await client.connect()

        if not await client.is_user_authorized():
            await client.send_code_request(phone)
            try:
                code = input("Введите код: ")
                await client.sign_in(phone, code)
            except SessionPasswordNeededError:
                password = input("Пароль 2FA: ")
                await client.sign_in(password=password)

    elif choice == '2':
        session_files = [f for f in os.listdir(SESSIONS_DIR) if f.endswith('.session')]

        if not session_files:
            print("Сессии не найдены.")
            return None, None

        print("\nДоступные сессии:")
        for i, f in enumerate(session_files):
            print(f"{i + 1}. {f}")

        idx = int(input("Выберите сессию: ")) - 1
        session_file = os.path.join(SESSIONS_DIR, session_files[idx])

        client = TelegramClient(
            session_file,
            API_ID,
            API_HASH,
            device_model='Desktop',
            system_version='Windows 10',
            app_version='4.7.3 x64',
            lang_code='en',
            system_lang_code='en-US'
        )

        await client.connect()

    else:
        print("Неверный выбор.")
        return None, None

    if not await client.is_user_authorized():
        print("Не удалось авторизоваться.")
        return None, None

    me = await client.get_me()
    account_name = me.first_name
    print(f"Подключен аккаунт: {account_name}")

    return client, account_name


async def leave_all_dialogs(client):
    """Выход из всех чатов, групп и каналов"""
    log_lines = []
    count = 0

    async for dialog in client.iter_dialogs():
        entity = dialog.entity

        try:
            # Пропускаем личные чаты
            if dialog.is_user:
                continue

            await client.delete_dialog(entity)
            msg = f"[-] Вышел: {dialog.name}"
            print(msg)
            log_lines.append(msg)
            count += 1
            await asyncio.sleep(0)

        except FloodWaitError as e:
            print(f"⏳ FloodWait: ждем {e.seconds} сек.")
            await asyncio.sleep(e.seconds + 0)
        except RPCError as e:
            print(f"⚠️ RPC ошибка: {e}")
        except Exception as e:
            print(f"⚠️ Ошибка при выходе из {dialog.name}: {e}")

    return log_lines, count


async def main():
    client, account_name = await connect_account()
    if not client:
        return





    # === ВЫБОР РЕЖИМА ===
    print("\nРежимы работы:")
    print("1 — Отписка от каналов + групп по ключевым словам")
    print("2 — ВЫЙТИ ИЗО ВСЕХ чатов и каналов")

    mode = input("👉 Выберите режим (1/2): ").strip()

    log_lines = []

    # =======================
    # РЕЖИМ 2 — ВСЁ УДАЛИТЬ
    # =======================
    if mode == "2":
        print("\n🔥 ВНИМАНИЕ: будет выполнен выход из ВСЕХ чатов и каналов")
        confirm = input("Введите YES для подтверждения: ").strip()

        if confirm != "YES":
            print("❌ Отменено")
            await client.disconnect()
            return

        log_lines, count = await leave_all_dialogs(client)
        print(f"\n✅ Завершено. Вышли из {count} чатов/каналов")

    # =======================
    # РЕЖИМ 1 — ПО КЛЮЧАМ
    # =======================
    else:
        keywords = input(
            "🔍 Введите ключевые слова для отписки от групп (через запятую): "
        ).strip().lower().split(',')

        keywords = [k.strip() for k in keywords if k.strip()]
        print(f"🧹 Ключевые слова: {', '.join(keywords) if keywords else '— нет —'}")

        count_channels, count_groups = 0, 0

        async for dialog in client.iter_dialogs():
            entity = dialog.entity
            title = (getattr(entity, 'title', '') or '').lower()

            try:
                # Каналы
                if getattr(entity, "broadcast", False):
                    await client.delete_dialog(entity)
                    msg = f"[-] Отписался от канала: {dialog.name}"
                    print(msg)
                    log_lines.append(msg)
                    count_channels += 1
                    await asyncio.sleep(0)

                # Группы по ключам
                elif getattr(entity, "megagroup", False):
                    if any(k in title for k in keywords):
                        await client.delete_dialog(entity)
                        msg = f"[-] Вышел из группы: {dialog.name}"
                        print(msg)
                        log_lines.append(msg)
                        count_groups += 1
                        await asyncio.sleep(0)

            except FloodWaitError as e:
                print(f"⏳ FloodWait: ждем {e.seconds} сек.")
                await asyncio.sleep(e.seconds + 0)
            except RPCError as e:
                print(f"⚠️ RPC ошибка: {e}")
            except Exception as e:
                print(f"⚠️ Ошибка при обработке {dialog.name}: {e}")

        print(f"\n✅ Очистка завершена. Каналов: {count_channels}, Групп: {count_groups}")

    # === СОХРАНЕНИЕ ЛОГА ===
    with open("unsubscribed.log", "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines))

    print("📄 Лог сохранён в unsubscribed.log")
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
