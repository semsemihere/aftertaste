import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL")
DISCORD_GUILD_ID = int(os.environ["DISCORD_GUILD_ID"])
DISCORD_OWNER_ID = int(os.environ["DISCORD_OWNER_ID"])

if not DISCORD_BOT_TOKEN:
    raise ValueError("No Discord bot token found in environment variables")

if not GOOGLE_API_KEY:
    raise ValueError("No Google API key found in environment variables")

if not LLM_MODEL:
    raise ValueError("No LLM model found in environment variables")

if not DISCORD_GUILD_ID:
    raise ValueError("No Discord guild ID found in environment variables")

if not DISCORD_OWNER_ID:
    raise ValueError("No Discord owner ID found in environment variables")

