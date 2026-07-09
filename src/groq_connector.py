from typing import TypeVar
from pathlib import Path
import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=env_path)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")


class GroqLLM:
    def __init__(self):
        self.chat = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0.5,
            api_key=GROQ_API_KEY,
        )

    async def structured_output(
        self,
        system_prompt: str,
        user_prompt: str,
        expected_output: type[T],
    ) -> T:
        structured_llm = self.chat.with_structured_output(expected_output)
        return await structured_llm.ainvoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )

    async def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        response = await self.chat.ainvoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )
        return response.content


class _LazyGroqLLM:
    _instance: GroqLLM | None = None

    def _get(self) -> GroqLLM:
        if self._instance is None:
            self._instance = GroqLLM()
        return self._instance

    async def structured_output(
        self,
        system_prompt: str,
        user_prompt: str,
        expected_output: type[T],
    ) -> T:
        return await self._get().structured_output(
            system_prompt, user_prompt, expected_output
        )

    async def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        return await self._get().generate_text(system_prompt, user_prompt)


llm = _LazyGroqLLM()
