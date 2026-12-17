from llmclient import LLMClient
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional

load_dotenv()

class Memory:
    # a short time memory block, used to save the action and reflection
    def __init__(self):
        self.records: List[Dict[str, Any]] = []

    def add_record(self, record_type:str,content:str):
        #add record in the memory
        record = {"type":record_type,"content":content}
        self.records.append(record)
        print(f"memory updated with record: {record}")

    def get_trajectory(self) -> str:
        #reform all records into string, which used in prompt
        trajectory_parts = []
        for record in self.records:
            if record["type"] == "execution":
                trajectory_parts.append(f"---code from last step---\n{record['content']}")
            elif record["type"] == "reflection":
                trajectory_parts.append(f"---feedbacks---\n{record['content']}")
        return "\n\n".join(trajectory_parts)

    def get_last_trajectory(self) -> Optional[str]:
        #get the latest result, if not exist return None

        for record in reversed(self.records):
            if record["type"] == "execution":
                return record["content"]
        return None

INITIAL_PROMPT_TEMPLATE = """
You are an expert python programmer. Write a python function as requested as follows.
The code should contain function signature, string of the document and follow the PEP 8 standard.

Your task: {task}

Only output the code and do not provide unnecessary explanation.
"""

REFLECTION_PROMPT_TEMPLATE = """
you are a expert in software engineer, you check the code with high standard and looking for code with the best performance. 

you need to check following python code and find out it's bottle neck on <strong> algorithms efficiency </strong> 

The original task: {task}

The code to be checked: 
```python
{code}
```

Please analyse the big o notation of this code and think if there exist any <strong> better algorithms </strong>. If there is, clearly point out the shortage of present code and give a proper and exact method to improve it.
Only return "Don't need improvement" until the code have optimal algorithms.   
Only output your feedback and do not provide unnecessary explanation.
"""

REFINE_PROMPT_TEMPLATE = """
You are an expert python programmer. you are getting feedback from another expert.

The original task: {task}

Your code last time: 
{last_code_attempt}

Feedback: {feedback}

According to the feedback, improve your code and generate a new version.
The code should contain function signature, string of the document and follow the PEP 8 standard.
Only output the code and do not provide unnecessary explanation.
"""

class ReflectionAgent:
    def __init__(self,llm_client,max_iterations=2):
        self.llm_client = llm_client
        self.memory=Memory()
        self.max_iterations = max_iterations

    def _get_llm_respone(self,prompt:str) -> str:
        #This method used to call llm and get response
        message = [{"role":"user","content":prompt}]
        response_text = self.llm_client.think(messages=message) or ""
        return response_text

    def run(self,task:str):
        print(f"begin to work on task: {task}")

        #1.Initialize
        print("\n---try to initialize---")
        initial_prompt = INITIAL_PROMPT_TEMPLATE.format(task=task)
        initial_code = self._get_llm_respone(initial_prompt)
        self.memory.add_record("execution",initial_code)

        #2.Reflection
        for i in range(self.max_iterations):
            print(f"\n---iteration: {i+1}/{self.max_iterations}---")

            #a.check the code
            last_code=self.memory.get_last_trajectory()
            print(f"Checking the code...{last_code}")
            if last_code is None:
                print("No code got from the llm")
                break
            reflect_prompt=REFLECTION_PROMPT_TEMPLATE.format(task=task,code=last_code)
            feedback = self._get_llm_respone(reflect_prompt)
            self.memory.add_record("reflection",feedback)

            #b. check if the code reaches optimal
            if "Don't need improvement" in feedback:
                print(f"\n---Reached the optimal code---")
                break

            #c. optimization
            print("----Optimizing----")
            refine_prompt=REFINE_PROMPT_TEMPLATE.format(task=task,last_code_attempt=last_code,feedback=feedback)
            refined_code = self._get_llm_respone(refine_prompt)
            self.memory.add_record("execution",refined_code)

        final_code = self.memory.get_last_trajectory()
        print(f"work complete. The final code is \n{final_code}")
        return final_code

#An example of Reflection Agent
if __name__ == "__main__":


    try:
        llm = LLMClient()

    except Exception as e:
        print(e)
        exit()

    reflectionAgent = ReflectionAgent(llm_client=llm, max_iterations=3)
    task = "Write a python code, find all prime numbers from 1 to 100"
    reflectionAgent.run(task)


