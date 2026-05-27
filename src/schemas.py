from pydantic import BaseModel
from typing import Optional, List
from typing_extensions import TypedDict

class EtymologyResult(BaseModel):
    # common
    word: str
    meaning: str
    translation: List[str]
    mnemonics: str

    # optional
    false_friend: Optional[str]
    spanish_etymology: Optional[str]
    common_origin_etymology: Optional[str]
    divergence_etymology: Optional[str]


# Here will be all the schemas, for example the states of the nodes, and their inputs and outputs.

class EtymologyState(TypedDict):
    # input
    spanish_word: str
    infinitive: Optional[str]
    # word lookup
    definition: Optional[List[str]]
    translation: Optional[List[str]]

    # false friends lookup
    is_false_friend: Optional[bool]
    english_false_friend: Optional[str]

    # etymology lookup
    spanish_etymology: Optional[str]
    english_false_friend_etymology: Optional[str]
    common_origin_etymology: Optional[str]
    spanish_divergence: Optional[str]
    english_divergence: Optional[str]

    # mnemonics
    mnemonics: Optional[str]

class EtymologyDifference(BaseModel):
    common_origin: str
    english_divergence: str
    spanish_divergence: str

