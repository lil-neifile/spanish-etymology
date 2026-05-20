import os
from typing import Optional, Type, TypeVar

from dotenv import load_dotenv
from pydantic import BaseModel

try:
    from langchain_core.messages import HumanMessage, SystemMessage
    from langchain_groq import ChatGroq
except ImportError:  # pragma: no cover - handled at runtime when dependency missing
    ChatGroq = None
    HumanMessage = None
    SystemMessage = None


load_dotenv()

StructuredModel = TypeVar("StructuredModel", bound=BaseModel)


class GroqLLM:
    def __init__(
        self,
        model: str = "openai/gpt-oss-120b",
        temperature: float = 0.3,
        api_key: Optional[str] = None,
    ):
        self.model = model
        self.temperature = temperature
        self.api_key = api_key or os.getenv("GROQ_API_KEY")

        self.chat = None
        if ChatGroq and self.api_key:
            self.chat = ChatGroq(
                model=self.model,
                temperature=self.temperature,
                api_key=self.api_key,
            )

    @property
    def enabled(self) -> bool:
        return self.chat is not None

    async def structured_output(
        self,
        system_prompt: str,
        user_prompt: str,
        expected_output: Type[StructuredModel],
    ) -> Optional[StructuredModel]:
        if not self.enabled:
            return None

        runnable = self.chat.with_structured_output(expected_output)
        response = await runnable.ainvoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )
        return response
