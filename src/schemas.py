from typing import Any, Optional

from pydantic import BaseModel, Field


class EtymologyDifference(BaseModel):
    common_origin: str
    english_divergence: str
    spanish_divergence: str


class MnemonicResponse(BaseModel):
    mnemonic: str


class EtymologyState(BaseModel):
    spanish_word: str

    meaning: list[str] = Field(default_factory=list)
    translation: list[str] = Field(default_factory=list)

    is_false_friend: bool = False
    english_false_friend: Optional[str] = None

    spanish_etymology: Optional[str] = None
    english_false_friend_etymology: Optional[str] = None
    common_origin_etymology: Optional[str] = None
    spanish_divergence: Optional[str] = None
    english_divergence: Optional[str] = None

    mnemonics: Optional[str] = None
    warnings: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)

    llm: Any = None

    model_config = {
        "arbitrary_types_allowed": True,
    }


class EtymologyResult(BaseModel):
    word: str
    meaning: list[str] = Field(default_factory=list)
    translation: list[str] = Field(default_factory=list)
    mnemonics: str = ""

    is_false_friend: bool = False
    false_friend: Optional[str] = None

    spanish_etymology: Optional[str] = None
    english_false_friend_etymology: Optional[str] = None
    common_origin_etymology: Optional[str] = None
    spanish_divergence: Optional[str] = None
    english_divergence: Optional[str] = None

    warnings: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)

