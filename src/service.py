from src.linguistics import fetch_word_definition
from schemas import EtymologyResult
import asyncio

async def main():
    word = input("Enter a Spanish word: ")
    definition = await fetch_word_definition(word)
    print(definition)

if __name__ == "__main__":
    asyncio.run(main())


# Here will be the Node calling, whereas the Nodes will lie in a different file. 
