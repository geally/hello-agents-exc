# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.
from dotenv import load_dotenv
from openai.resources.beta.threads import messages

from llm import MyLLM

load_dotenv()

llm = MyLLM(provider="modelscope")
# Press the green button in the gutter to run the script.
messages = [{"role":"user","content":"Hello, introduce your self"}]

response_stream = llm.think(messages)

print("ModelScope Response:")
for chunk in response_stream:
    print(chunk,flush=True)
    pass