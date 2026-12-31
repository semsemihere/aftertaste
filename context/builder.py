import discord 

from context.schemas import (
    ThreadContext,
    ConversationMessage
)

# Get the original message that created the thread
async def get_original_message(thread: discord.Thread) -> discord.Message | None:
    parent = thread.parent

    if not isinstance(parent, discord.TextChannel):
        return None

    try: 
        return await parent.fetch_message(thread.id)
    except discord.HTTPException:
        return None

# Get the thread context from the original message
async def get_thread_history(
        thread: discord.Thread, 
        bot_id: int, 
        current_message_id: int, 
        limit: int = 50,
) -> list[ConversationMessage]:

    messages = [
        msg 
        async for msg in thread.history(
            limit=limit,
            oldest_first=False,
        )
    ]

    messages.reverse()

    user_messages = {}        # id : user message  
    linked_replies = {}       # id : [reply]
    legacy_replies = []       # bot replies before replies
    
    for msg in messages:
        # skip originla thread message 
        if msg.id == thread.id: 
            continue 

        # skip other bots 
        if msg.author.bot and msg.author.id != bot_id:
            continue 

        content = msg.content.replace(
            f"<@{bot_id}>", ""
        ).replace(
            f"<@!{bot_id}>", ""
        ).strip() 

        if not content: 
            continue

        # User messages
        if msg.author.id != bot_id: 
            if msg.id >= current_message_id: 
                continue 

            user_messages[msg.id] = ConversationMessage(
                message_id=msg.id, 
                role="user",
                content=content
            )

        # Assistant messages
        else:
            reply = ConversationMessage(
                message_id=msg.id,
                role="assistant", 
                content=content,
            )

            reference_id = (
                msg.reference.message_id
                if msg.reference
                else None
            )

            if reference_id is not None:
                if reference_id < current_message_id:
                    linked_replies.setdefault(
                        reference_id, []
                    ).append(reply)

            elif msg.id < current_message_id: 
                legacy_replies.append(reply)

    # Reconstruct Logical Conversation order 
    ordered_messages = [] 

    for message_id, user_message in user_messages.items():
        ordered_messages.append(
            (message_id, user_message)
        )

        for reply in linked_replies.get(message_id, []):
            ordered_messages.append(
                (message_id, reply)
            )

    for reply in legacy_replies:
        ordered_messages.append(
            (reply.message_id, reply)
        )

    ordered_messages.sort(
        key=lambda item: item[0]
    )

    return [
        message
        for _, message in ordered_messages
    ]

async def build_context(
        message: discord.Message,
        bot_id: int, 
        user_input: str, 
) -> ThreadContext: 
    thread = message.channel 

    if not isinstance(thread, discord.Thread):
        raise ValueError("Message is not in a thread")

    original = await get_original_message(thread)

    history = await get_thread_history(
        thread=thread,
        bot_id=bot_id,
        current_message_id=message.id,
    )

    return ThreadContext(
        thread_id=thread.id,
        thread_name=thread.name,
        original_message_id=original.id if original else None,
        original_note=original.content if original else "",
        attachment_urls=[
            attachment.url for attachment in original.attachments
            ] if original else [],
        history=history,
        current_question=user_input,
    )