import telegram
import logging

class TelegramBot:
    """
    A bot for sending notifications to a Telegram channel.
    """
    def __init__(self, token, chat_id):
        self.token = token
        self.chat_id = chat_id
        try:
            self.bot = telegram.Bot(token=self.token)
        except Exception as e:
            # Use basic print here since logging might not be configured yet
            print(f"Failed to initialize Telegram bot: {e}")
            self.bot = None

    def send_message(self, message):
        if not self.bot:
            print("Telegram bot is not initialized. Cannot send message.")
            return
        try:
            self.bot.send_message(chat_id=self.chat_id, text=message)
        except Exception as e:
            print(f"Failed to send message to Telegram: {e}")

    def send_file(self, file_path, caption=""):
        if not self.bot:
            print("Telegram bot is not initialized. Cannot send file.")
            return
        try:
            with open(file_path, 'rb') as f:
                self.bot.send_document(chat_id=self.chat_id, document=f, caption=caption)
        except Exception as e:
            print(f"Failed to send file to Telegram: {e}")

class TelegramLogHandler(logging.Handler):
    """
    A custom logging handler that sends log records to a Telegram chat.
    """
    def __init__(self, telegram_bot):
        super().__init__()
        self.telegram_bot = telegram_bot

    def emit(self, record):
        """
        Formats and sends the log record.
        """
        log_entry = self.format(record)
        # To avoid overly long messages, we can truncate them if needed.
        if len(log_entry) > 4000:
            log_entry = log_entry[:4000] + "..."
        self.telegram_bot.send_message(log_entry)
