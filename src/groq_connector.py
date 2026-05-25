import os
import json
import logging
from typing import Optional, Type, TypeVar

from dotenv import load_dotenv
from pydantic import BaseModel, SecretStr

try:
    from langchain_core.messages import HumanMessage, SystemMessage
    from langchain_groq import ChatGroq
except ImportError:  # pragma: no cover - handled at runtime when dependency missing
    ChatGroq = None
    HumanMessage = None
    SystemMessage = None


load_dotenv()

StructuredModel = TypeVar("StructuredModel", bound=BaseModel)
logger = logging.getLogger(__name__)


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
        self.last_error: Optional[str] = None

        self.chat = None
        if ChatGroq is None:
            self.last_error = "langchain-groq dependency is not available"
            logger.warning("Groq disabled: %s", self.last_error)
            return

        if not self.api_key:
            self.last_error = "GROQ_API_KEY is not set"
            logger.warning("Groq disabled: %s", self.last_error)
            return

        try:
            self.chat = ChatGroq(
                model=self.model,
                temperature=self.temperature,
                api_key=SecretStr(self.api_key),
            )
            logger.info("Groq client initialized with model=%s", self.model)
        except Exception as exc:
            self.last_error = f"failed to initialize ChatGroq client: {exc}"
            logger.exception("Groq initialization failed")

    @property
    def enabled(self) -> bool:
        return self.chat is not None

    @property
    def unavailable_reason(self) -> str:
        if self.enabled:
            return ""
        return self.last_error or "unknown error"

    async def structured_output(
        self,
        system_prompt: str,
        user_prompt: str,
        expected_output: Type[StructuredModel],
    ) -> Optional[StructuredModel]:
        chat = self.chat
        if chat is None or HumanMessage is None or SystemMessage is None:
            if self.last_error is None:
                self.last_error = "chat client is unavailable"
            logger.warning(
                "Groq structured output skipped for %s: %s",
                expected_output.__name__,
                self.last_error,
            )
            return None

        try:
            logger.info(
                "Groq structured output request model=%s schema=%s",
                self.model,
                expected_output.__name__,
            )
            runnable = chat.with_structured_output(expected_output)
            response = await runnable.ainvoke(
                [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=user_prompt),
                ]
            )
            self.last_error = None
            logger.info("Groq structured output success schema=%s", expected_output.__name__)
            return expected_output.model_validate(response)
        except Exception as exc:
            # Some models may reject tool/structured-output mode. Let callers use fallbacks.
            self.last_error = f"structured output request failed: {exc}"
            logger.exception(
                "Groq structured output failed model=%s schema=%s",
                self.model,
                expected_output.__name__,
            )

            fallback_response = await self._json_fallback_output(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                expected_output=expected_output,
            )
            if fallback_response is not None:
                return fallback_response
            return None

    async def _json_fallback_output(
        self,
        system_prompt: str,
        user_prompt: str,
        expected_output: Type[StructuredModel],
    ) -> Optional[StructuredModel]:
        chat = self.chat
        if chat is None or HumanMessage is None or SystemMessage is None:
            return None

        schema_description = expected_output.model_json_schema()
        json_system_prompt = (
            f"{system_prompt}\n\n"
            "Return only valid JSON with no markdown, no explanations, and no extra keys."
        )
        json_user_prompt = (
            f"{user_prompt}\n\n"
            "Required JSON schema:\n"
            f"{json.dumps(schema_description, ensure_ascii=True)}"
        )

        try:
            logger.info(
                "Groq JSON fallback request model=%s schema=%s",
                self.model,
                expected_output.__name__,
            )
            response = await chat.ainvoke(
                [
                    SystemMessage(content=json_system_prompt),
                    HumanMessage(content=json_user_prompt),
                ]
            )

            raw_content = getattr(response, "content", "")
            if isinstance(raw_content, list):
                raw_content = "\n".join(str(item) for item in raw_content)

            parsed = json.loads(str(raw_content).strip())
            validated = expected_output.model_validate(parsed)
            self.last_error = None
            logger.info("Groq JSON fallback success schema=%s", expected_output.__name__)
            return validated
        except Exception as exc:
            self.last_error = f"JSON fallback failed: {exc}"
            logger.exception(
                "Groq JSON fallback failed model=%s schema=%s",
                self.model,
                expected_output.__name__,
            )
            return None
