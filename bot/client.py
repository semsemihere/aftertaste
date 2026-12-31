import discord
from discord.ext import commands
from agents.assistant import assistant
from bot.events import register_events

def create_bot() -> commands.Bot:
    intents = discord.Intents.default()
    intents.message_content = True 

    bot = commands.Bot(
        command_prefix="!",
        intents=intents
    )

    @bot.event 
    async def on_ready():
        print(f'Logged in as {bot.user.name} - {bot.user.id}')
        print('------')

    register_events(bot)

    @bot.command()
    async def ping(ctx):
        await ctx.send('Pong!')


    @bot.command()
    async def ask(ctx, *, question: str):
        async with ctx.typing():
            result = await assistant.run(question)

        response = result.output

        for i in range( 0, len(response), 2000):
            await ctx.send(response[i:i + 2000])

    return bot