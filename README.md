# Telegram Cleanup Tool 🧹

> 🧠 Portfolio project  
> Async Telegram automation tool built with Python & Telethon

CLI-утилита для массовой очистки Telegram-аккаунта:
- отписка от каналов
- выход из групп по ключевым словам
- полный выход изо всех чатов и каналов

---

## 🚀 Features

- Авторизация нового аккаунта или работа с существующими `.session`
- Хранение сессий в папке `Sessions`
- Два режима очистки:
  - по ключевым словам
  - полный выход из всех чатов
- Асинхронная обработка диалогов
- Обработка FloodWait и RPC ошибок
- Логирование действий в файл

---

## 🧠 Why this project?

This project demonstrates:
- async programming with Telethon
- Telegram session & authorization handling
- FloodWait / RPC error handling
- CLI interaction and logging
- secure work with environment variables

---

## 📦 Installation

```bash
git clone https://github.com/USERNAME/telegram-cleanup-tool.git
cd telegram-cleanup-tool
pip install -r requirements.txt
