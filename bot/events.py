import discord
from discord.ext import commands

from config import DISCORD_OWNER_ID, DISCORD_GUILD_ID
from agents.assistant import run_assistant
from context.builder import build_context
from utils.concurrency import concurrency 

import logging

logger = logging.getLogger(__name__)

def register_events(bot: commands.Bot):

    @bot.event
    async def on_message(message: discord.Message):
        if message.author.bot:
            return

        if message.guild is None: 
            return 

        # Restrict to owner & personal server 
        if message.author.id != DISCORD_OWNER_ID or message.guild.id != DISCORD_GUILD_ID:
            return

        # Handles existing prefix commands 
        await bot.process_commands(message)

        # Only response inside thread
        if not isinstance(message.channel, discord.Thread):
            return

        # Check mention
        is_mentioned = bot.user in message.mentions

        # Check reply
        is_reply = False 

        if message.reference and message.reference.message_id:
            referenced = message.reference.resolved

            if referenced is None: 
                try:
                    referenced = await message.channel.fetch_message(
                        message.reference.message_id    
                    )

                except discord.HTTPException:
                    referenced = None 

            if isinstance(referenced, discord.Message):
                is_reply = referenced.author.id == bot.user.id

        # Hybrid trigger
        if not (is_mentioned or is_reply):
            return

        # Remove bot mention from user input 
        user_input = message.content.replace(
            f"<@{bot.user.id}", ""
        ).replace(
            f"<@!{bot.user.id}", ""
        ).strip() 

        if not user_input: 
            return

        # Concurrency 
        async with concurrency.acquire(message.channel.id):
            try:
                async with message.channel.typing():
                    context = await build_context(
                        message=message,
                        bot_id=bot.user.id,
                        user_input=user_input,
                    )

                    #debugging
                    print(context.model_dump_json(indent=2))

                    response = await run_assistant(context)

            except Exception as error:
                logger.exception("Failed to process the request")

                status_code = getattr(error, "status_code", None)

                if status_code in {500,502,503,504}:
                    response = (
                        "지금 AI 서버가 일시적으로 불안정해."
                        "잠시 후 다시 질문해 줘!"
                    )

                elif status_code == 429:
                    error_message = (
                        "AI API 사용 한도에 도달했어."
                        "호출 제한이나 할당량을 확인해 줘."
                    )

                elif status_code in {401, 403}:
                    error_message = (
                        "API 인증 또는 접근 권한에 문제가 있어. "
                        "설정을 확인해 줘."
                    )

                elif status_code == 404:
                    error_message = (
                        "현재 설정된 모델을 사용할 수 없어. "
                        "모델 설정을 확인해 줘."
                    )

                elif isinstance(error, TimeoutError):
                    error_message = (
                        "응답 시간이 너무 길어졌어. "
                        "다시 한번 질문해 줘."
                    )

                else:
                    error_message = (
                        "답변을 생성하는 중 문제가 발생했어. "
                        "실행 로그를 확인해 줘."
                    )

                try: 
                    await message.reply(
                        error_message,
                        mention_author=False,
                    )
                except discord.HTTPException:
                    logger.exception("Failed to send error message")

        # Send Response
        for i in range(0, len(response), 2000):
            await message.reply(
                response[i:i + 2000],
                mention_author=False
            )