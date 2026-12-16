from idlelib import history

from llmclient import LLMClient
import React_methods
from dotenv import load_dotenv
import re
import os
#An example of ReAct prompt

REACT_PROMPT_TEMPLATE = """
You can use tools I provided.

Tools list:{tools}

Response exactly same as I listed as follows:

Thought: Your thinking process, used to analyse the problem, divide the takt and makeing following paln.

Action: Your action should be same as defined follows:
- '{{tool_name}}[{{tool_input}}]': when using a tool
- 'Finish[final answer]' when find the result, the final answer should not contain line terminators
- when you find sufficient information to answer the question, you should use Finish[final answer] after the Action:


Please solve the following questions

Question: {question}
History: {history}
"""
load_dotenv()

class ReActAgent:
    #The ReAct Agent
    def __init__(self, llm_client: LLMClient, tool_executor: React_methods.ToolExecutor, max_steps: int = 3):
        self.llm_client = llm_client
        self.tool_executor = tool_executor
        self.max_steps = max_steps
        self.history = []

    def run(self,question: str):
        #Run the ReAct agent to answer a question
        self.history = [] #clean the history
        current_step = 0

        while current_step < self.max_steps:
            current_step += 1
            print(f"This is the {current_step} step")

            #1. Initialize the prompt
            tools_desc = self.tool_executor.get_all_tools()
            history_str="\n".join(self.history)
            prompt = REACT_PROMPT_TEMPLATE.format(
                tools=tools_desc,
                question=question,
                history=history_str
            )
#            print(prompt)
            #2. Use LLM
            messages = [{"role":"user","content":prompt}]
#            print(messages)
            response_text = self.llm_client.think(messages=messages)

            if not response_text:
                print("No answer provided.")
                break
            #3. Treat the output of LLM
            thought, action = self._parse_output(response_text)
            print(response_text)

            if thought:
                print(f"Thought: {thought}")

            if not action:
                print("No action provided.")
                break

            #4. Action
            if action.startswith("Finish"):
                final = re.match(r"Finish\[(.*)\]", action).group(1)
                print(f"Final answer is: {final}")
                return final

            tool_name, tool_input = self._parse_action(action)
            if not tool_name or not tool_input:
                #For not supported Action format
                continue

            print(f"Action about: {tool_name}{tool_input}")

            tool_function = self.tool_executor.get_tool(tool_name)
            if not tool_function:
                observation = f"Error, can't find tool: {tool_name}"
            else:
                observation = tool_function(tool_input)

            print(f"Observation: {observation}")

            #Add the Action and Observation into history
            self.history.append(f"Action: {action}")
            self.history.append(f"observation{observation}")

        #When the while loop ends return the text about end of loop
        print("Reached the maximum steps, progress ends.")

        return None


    def _parse_output(self, text: str):
        #Extract Thought and Action from the llm response text
        #Thought: regular expression, matching until Action or the end of text
        thought_match = re.search(r"Thought:\s*(.*?)(?=\nAction: |$)", text, re.DOTALL)
        #Action: regular expression, matching until the end of text
        action_match = re.search(r"Action:\s*(.*?)$", text, re.DOTALL)
        thought = thought_match.group(1).strip() if thought_match else None
        action = action_match.group(1).strip() if action_match else None
        return thought, action

    def _parse_action(self,action_text: str):
        #Extract the tool name and tool input from action text
        match = re.match(r"(\w+)\[(.*)\]", action_text, re.DOTALL)
        if match:
            return match.group(1), match.group(2)
        return None, None


#An example using the ReAct Agent

if __name__ == "__main__":
    llm=LLMClient()
    tool_executor = React_methods.ToolExecutor()
    question = "Help me find the latest dell laptop and make a short summary about it's character"
    search_description="a search engine, use this tool if no information can be found from local information"
    tool_executor.register_tool("search", search_description, React_methods.search)
    agent=ReActAgent(llm,tool_executor)
    agent.run(question)
