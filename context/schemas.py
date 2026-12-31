from pydantic import BaseModel, Field, Field 

class ConversationMessage(BaseModel):
    message_id: int 
    role: str
    content: str 

class ThreadContext(BaseModel):
    thread_id: int 
    thread_name: str 

    original_message_id: int | None = None 
    original_note: str = ""

    attaachment_urls: list[str] = Field(default_factory=list)

    history: list[ConversationMessage] = Field(
        default_factory=list
    )

    current_question: str

