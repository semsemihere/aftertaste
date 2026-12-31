from config import DISCORD_BOT_TOKEN
from bot.client import create_bot

def main():
    bot = create_bot()
    bot.run(DISCORD_BOT_TOKEN)
    print("Hello from aftertaste!")


if __name__ == "__main__":
    main()