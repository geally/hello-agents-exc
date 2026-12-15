import os
from urllib import response

from openai import OpenAI
from dotenv import load_dotenv
from typing import Dict, List

load_dotenv() #loading the environment variables from .env file

class LLMClient:
    "A client to use any OpenAI API service."
    #Get parameters from environment variable or env file and pass them to the function OpenAI
    def __init__(self, model: str = None, api_key: str = None, base_url: str = None, timeout: int = None):
        self.model = model or os.getenv('LLM_MODEL_ID')
        api_key = api_key or os.getenv('LLM_API_KEY')
        base_url = base_url or os.getenv('LLM_BASE_URL')
        timeout = timeout or int(os.getenv('LLM_TIMEOUT',60))

        if not all ([self.model, api_key, base_url]):
            raise ValueError

        self.client = OpenAI(api_key=api_key, base_url=base_url, timeout=timeout)

    #Passing the historical message through API to the model
    def think(self,messages: List[Dict[str,str]],temperature: float = 0) -> str:
        print(f'Using model: {self.model}')
        try:
            response = self.client.chat.completions.create(model=self.model, temperature=temperature, messages=messages,stream=True)
            print("Response success")
            collected_content = []

            #collect the stream and merge them together
            for chunk in response:
                if not chunk.choices:
                    continue
                content = chunk.choices[0].delta.content or ""
                print(content,end="",flush=True)
                collected_content.append(content)
            print()
            return "".join(collected_content) #join all element from the list together
        except Exception as e:
            print(f'Failed AIP use{e}')
            return "None"


# -- an example for llmclient ---

if __name__ == "__main__":
    try:
        client = LLMClient()
        exampleMessage=[{"role":"system","content":"What can I help you"},{"role":"user","content":"Help me calculate 1+1"}]
        print("---using the LLM---")
        responseText = client.think(exampleMessage)
        print("\n\n --response text--")
#        print(responseText)
    except ValueError as e:
        print(e)
