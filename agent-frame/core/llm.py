import os
from typing import Optional
from openai import OpenAI
from llmclient import LLMClient

class MyLLM(LLMClient):
    def __init__(self, model: Optional[str] = None,
                 api_key: Optional[str] = None,
                 base_url: Optional[str] = None,
                 provider: Optional[str] = None,
                 **kwargs):
        if provider == "modelscope": # check if provider is the modelscope we want
            print("Using the modelscope provider as defined")
            self.provider = "modelscope"

            #check the API
            self.api_key = api_key or os.environ.get("SERPAPI_API_KEY")
            self.base_url = base_url or os.environ.get("LLM_BASE_URL")

            if not self.api_key:
                raise ValueError("No API key provided")

            #Other model parameters
            self.model = model or os.environ.get("LLM_MODEL_ID")
            self.temperature = kwargs.get("temperature",0.7)
            self.max_tokens=kwargs.get("max_tokens")
            self.timeout = kwargs.get("timeout",60)

            #An example of create OpenAI client
            self.client = OpenAI(api_key=self.api_key,base_url=self.base_url,timeout=self.timeout)

        else:
            super().__init__(model=model, api_key=api_key, base_url=base_url, provider=provider,**kwargs)



