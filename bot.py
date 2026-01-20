import re
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ВСТАВЬ СЮДА СВОЙ ТОКЕН ОТ B
TOKEN = "8553276584:AAGjTLXqzoGy-eGH6Vh6dHcrP96cDzUiPQk"

def clean_line(line):
    """Очищает одну строку по правилам"""
    
    # Убираем пробелы по краям
    line = line.strip()
    
    # Если строка пустая — пропускаем
    if not line:
        return None
    
    # Разделяем по разным разделителям
    parts = re.split(r'[;:|,\t]', line)
    parts = [p.strip() for p in parts if p.strip()]
    
    if len(parts) < 2:
        return None
    
    # 1. Берём первый элемент как email
    email = parts[0]
    
    # Проверка базовой валидности email
    if '@' not in email or '.' not in email:
        return None
    
    # 2. Находим последний НЕ ссылочный элемент как пароль
    password = None
    for part in reversed(parts[1:]):
        # Пропускаем элементы с http/https
        if 'http:' in part.lower() or 'https:' in part.lower():
            continue
        # Пропускаем элементы похожие на URL
        if part.startswith('www.') or '.com' in part or '.ru' in part:
            continue
        password = part
        break
    
    if not password:
        return None
    
    # 3. Убираем всё после http/https в пароле (на всякий случай)
    password = re.split(r'https?:', password, flags=re.IGNORECASE)[0].strip()
    
    return f"{email}:{password}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    await update.message.reply_text(
        "👋 Привет!\n\n"
        "Отправь мне:\n"
        "• Строки с email:password (или другими разделителями)\n"
        "• Файл .txt со строками\n\n"
        "Я очищу их и верну в формате email:password"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений"""
    text = update.message.text
    lines = text.split('\n')
    
    cleaned = []
    for line in lines:
        result = clean_line(line)
        if result:
            cleaned.append(result)
    
    if cleaned:
        response = '\n'.join(cleaned)
        await update.message.reply_text(f"✅ Очищено:\n\n{response}")
    else:
        await update.message.reply_text("❌ Не удалось обработать ни одной строки")

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка файлов"""
    # Получаем файл
    file = await update.message.document.get_file()
    
    # Скачиваем содержимое
    file_content = await file.download_as_bytearray()
    
    # Декодируем текст (пробуем разные кодировки)
    try:
        text = file_content.decode('utf-8')
    except:
        try:
            text = file_content.decode('windows-1251')
        except:
            await update.message.reply_text("❌ Не могу прочитать файл. Убедись, что это текстовый файл.")
            return
    
    # Обрабатываем строки
    lines = text.split('\n')
    cleaned = []
    
    for line in lines:
        result = clean_line(line)
        if result:
            cleaned.append(result)
    
    if cleaned:
        # Если строк много — отправляем файлом
        if len(cleaned) > 50:
            result_text = '\n'.join(cleaned)
            result_file = result_text.encode('utf-8')
            await update.message.reply_document(
                document=result_file,
                filename='cleaned.txt',
                caption=f"✅ Очищено {len(cleaned)} строк"
            )
        else:
            response = '\n'.join(cleaned)
            await update.message.reply_text(f"✅ Очищено {len(cleaned)} строк:\n\n{response}")
    else:
        await update.message.reply_text("❌ Не удалось обработать файл")

def main():
    """Запуск бота"""
    # Создаём приложение
    app = Application.builder().token(TOKEN).build()
    
    # Добавляем обработчики
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    
    # Запускаем
    print("🤖 Бот запущен!")
    app.run_polling()

if __name__ == '__main__':
    main()