from typing import Dict, Any
from serpapi import SerpApiClient
from dotenv import load_dotenv
import os

load_dotenv() #loading the environment variables from .env file

def search(query:str) -> str:
    "A searching engine, it will return search results from google"

#    print(f"searching for: {query}")
    try:
        api_key=os.getenv('SERPAPI_API_KEY')
        print(api_key)
        if not api_key:
            return "No API key provided in environment variable file"

        params = {"engine":"google","q":query,"api_key":api_key,"gl":"de","hl":"de",}

        client = SerpApiClient(params)
        results = client.get_dict()

        #Find the best answers
        #First find any answer box or any knowledge graph exist. If not, find the first three organic results
        if "answer_box_list" in results:
            return "".join(results["answer_box_list"])
        if "answer_box" in results and "answer" in results["answer_box"]:
            return "".join(results["answer_box"]["answer"])
        if "knowledge_graph" in results and "description" in results["knowledge_graph"]:
            return results["knowledge_graph"]["description"]
        if "organic_results" in results and results["organic_results"]:
            snippets =[
                f"[{i+1}]{res.get('title','')}\n{res.get('snippet','')}"
                for i,res in enumerate(results["organic_results"][:3])
            ]
            return "\n\n".join(snippets)
        else:
            return f"No results found about {query}"
    except Exception as e:
        return f"error in searching:{e}"


class ToolExecutor:
    "Used for manage and execute the tools"
    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}

    def register_tool(self, name:str, description: str, func: callable):
        #regist a new tool
        if name in self.tools:
            print(f"tool {name} already exists")
        self.tools[name] = {"description":description, "func":func}
        print(f"tool {name} registered")

    def get_tool(self, name:str) -> callable:
        #use a tool accoring its name
        return self.tools.get(name,{}).get("func")

    def get_all_tools(self) -> str:
        # return all tools and their descriptions
        return "\n".join([f"{name}:{info['description']}" for name,info in self.tools.items()])


#-- An example of initializing the tools

if __name__ == "__main__":
    #Initialize
    toolExecutor = ToolExecutor()

    #Regist the search function
    search_description = "a search engine, use this tool if no information can be found in local library"
    toolExecutor.register_tool("search", search_description, search)

    #print the tools
    print(toolExecutor.get_all_tools())

    #let the agent use the search function

    tool_name="search"
    tool_input = "when is the book do androids dream of electric sheep published"

    tool_function = toolExecutor.get_tool(tool_name)
    if tool_function:
        observation = tool_function(tool_input)
        print(observation)
    else:
        print(t"can't find tool {tool_name}")
