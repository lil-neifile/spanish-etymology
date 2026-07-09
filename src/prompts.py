

# Here will  dataclass for one place with all the prompts, so that we can easily import them in the nodes and change them if needed.


class  EtymologyPrompts:
    DIFFERENCES_PROMPT = """Act as a linguistics expert, specializing in etymology and word developement. Your focus is on words that are "false friends". These words have the same root and, consequently, origin, and then they diverged and began to mean different things.
                            As an input you will receive the Spanish word etymology and etymology of its English false friend. Your task is to find the common origin that they have, and then the divergence, which is the reason why they now have different meanings. 
                            Return your response in JSON format, where the common origin is under the key "common_origin", the English divergence under the key "english_divergence" and the Spanish divergence under the key "spanish_divergence".
                            """
    MNEMONICS_PROMPT = """Act as a linguistics expert, specializing in etymology and word developement. Your focus is on words that are "false friends". These words have the same root and, consequently, origin, and then they diverged and began to mean different things.
                            As an input you will receive the Spanish word etymology. Your task is to generate mnemonics that will help the user to remember the word and its meaning.
                            Return your response in JSON format, where the mnemonics is under the key "mnemonics".
                            """