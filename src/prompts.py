
class EtymologyPrompts:
    DIFFERENCES_SYSTEM_PROMPT = (
        "You are a linguistics expert focused on etymology and historical semantics. "
        "Given Spanish and English etymologies for false-friend pairs, identify shared origin "
        "and explain divergence in each language. Keep output short and practical for learners."
    )

    MNEMONIC_SYSTEM_PROMPT = (
        "You are a Spanish learning coach. Create a vivid and memorable mnemonic in English. "
        "It must connect the Spanish word, its meaning, and if present, a false-friend warning."
    )

    @staticmethod
    def build_differences_user_prompt(
        spanish_word: str,
        english_false_friend: str,
        spanish_etymology: str,
        english_etymology: str,
    ) -> str:
        return (
            f"Spanish word: {spanish_word}\n"
            f"English false friend: {english_false_friend}\n"
            f"Spanish etymology: {spanish_etymology}\n"
            f"English etymology: {english_etymology}\n"
            "Find: (1) common origin, (2) English divergence, (3) Spanish divergence."
        )

    @staticmethod
    def build_mnemonic_user_prompt(
        spanish_word: str,
        meanings: list[str],
        translation: list[str],
        false_friend: str | None,
    ) -> str:
        false_friend_text = false_friend if false_friend else "none"
        return (
            f"Spanish word: {spanish_word}\n"
            f"Meanings: {meanings}\n"
            f"Translations: {translation}\n"
            f"False friend (if any): {false_friend_text}\n"
            "Generate one short mnemonic and include one usage tip."
        )