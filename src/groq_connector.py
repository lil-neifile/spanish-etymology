from langchain_groq import ChatGroq

llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.5)

class GroqLLM:
    def __init__(self, model: str = "openai/gpt-oss-120b", temperature: float = 0.5):
        self.model = model
        self.temperature = temperature
        self.chat = ChatGroq(model=self.model, temperature=self.temperature)
    
    async def structured_output(self, user_prompt: str, expected_output): 
        response = await self.chat(
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )
        # Here we would have some logic to parse the response and ensure it matches the expected output format.
        return response


# Here will be class that uses Groq to call the LLM.
