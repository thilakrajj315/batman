import telegram

class TelegramBot:
    """
    A bot for sending notifications to a Telegram channel.
    """

    def __init__(self, token, chat_id):
        """
        Initializes the TelegramBot.
        """
        self.token = token
        self.chat_id = chat_id
        try:
            self.bot = telegram.Bot(token=self.token)
        except Exception as e:
            print(f"Failed to initialize Telegram bot: {e}")
            self.bot = None

    def send_message(self, message):
        """
        Sends a message to the Telegram channel.
        """
        if not self.bot:
            print("Telegram bot is not initialized.")
            return

        try:
            self.bot.send_message(chat_id=self.chat_id, text=message)
            print(f"Successfully sent message to Telegram: {message}")
        except Exception as e:
            print(f"Failed to send message to Telegram: {e}")

    def send_file(self, file_path, caption=""):
        """
        Sends a file to the Telegram channel.
        """
        if not self.bot:
            print("Telegram bot is not initialized.")
            return

        try:
            with open(file_path, 'rb') as f:
                self.bot.send_document(chat_id=self.chat_id, document=f, caption=caption)
            print(f"Successfully sent file to Telegram: {file_path}")
        except Exception as e:
            print(f"Failed to send file to Telegram: {e}")

if __name__ == '__main__':
    # Replace with your own bot token and chat ID
    # You can get a bot token by talking to the BotFather on Telegram.
    # You can get your chat ID by talking to the userinfobot on Telegram.
    BOT_TOKEN = "YOUR_BOT_TOKEN"
    CHAT_ID = "YOUR_CHAT_ID"

    bot = TelegramBot(BOT_TOKEN, CHAT_ID)

    # The bot will not be able to send a message without a valid token and chat ID.
    # bot.send_message("This is a test message from the Batman strategy bot.")
