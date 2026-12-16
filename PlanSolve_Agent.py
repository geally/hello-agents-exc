import ast
from idlelib import history

from llmclient import LLMClient
from dotenv import load_dotenv

load_dotenv()


PLANNER_PROMPT_TEMPLATE = """
you are a top expert. Your job is to divide one complex problem into different subtasks with few sample steps.
Make sure each subtask are independent, executable, and sorted by logical orders.
The output should be a python list, each element in this list is a string which describes the subtask.

Question:{question}

output the plan exact as following format, the prefix ```python and suffix ``` are necessary:

```python

["task1","task2","task3",...] 

```
"""

class Planner:
    def __init__(self,llm_client):
        self.llm_client = llm_client

    def plan(self,question:str) -> list[str]:
        # generate a plan according to the question
        prompt=PLANNER_PROMPT_TEMPLATE.format(question=question)
        messages=[{"role":"user","content":prompt}]
        print("---generating a plan---")

        response_text = self.llm_client.think(messages=messages) or ""
        print(f"A plan has been generated \n {response_text}")

        #treat the string from LLM
        try:
            #find the string between ```python```
            plan_str = response_text.split("```python")[1].split("```")[0].strip()
            plan = ast.literal_eval(plan_str)
            return plan if isinstance(plan,list) else []
        except(ValueError,SyntaxError,IndexError) as e:
            print(f"An error occurred while generating the plan: {e}")
            print(f"Response: {response_text}")
            return []
        except Exception as e:
            print(f"An error occurred while treating: {e}")
            return []


EXECUTOR_PROMPT_TEMPLATE = """
you are a top expert. Your job is to solve the problem according the given plan.
you will receive original question, a complete plan and finished steps and results until know
you need to focus on present task only output the solution of present task do not output any unrelated explanation and conversation

#original question
{question}

#complete plan 
{plan}

#finished steps and results
{history}

#present task
{current_step}

please only provide output about present task
"""

class Executor:
    def __init__(self,llm_client):
        self.llm_client = llm_client

    def execute(self,question:str,plan:list[str]) -> str:
        # solve the problem according the plan
        history = "" # save the finished steps and results

        print("---working according the plan---")

        for i, step in enumerate(plan):
            print(f"Step {i+1}/ {len(plan)}: {step}")
            prompt = EXECUTOR_PROMPT_TEMPLATE.format(question=question,plan=plan,history=history if history else "",current_step=step)

            messages = [{"role":"user","content":prompt}]

            response_text = self.llm_client.think(messages=messages) or ""
            #update the history
            history += f"Step {i+1}:{step} \nresult:{response_text}\n\n"
            print(f"Step{i+1} has finished. The result is {response_text}")

        #Return the final result when the loop ends
        final_answer = response_text
        return final_answer

class PlanAndSolveAgent:
    def __init__(self,llm_client):
        #Initialize the agent and create the planner and executor
        self.llm_client = llm_client
        self.planner = Planner(self.llm_client)
        self.executor = Executor(self.llm_client)

    def run(self,question: str):
        #first make plan and then execute
        print(f"Begin to solve the problem. The question is {question}")

        #1. use the planner
        plan = self.planner.plan(question)

        #test if plan was successfully generated
        if not plan:
            print("Terminated, no plan was generated")
            return
        #2. use the executor
        result = self.executor.execute(question,plan)
        print(f"COMPLETE! The result is {result}")

#An example using the PlanSolve Agent

if __name__ == "__main__":
    llm=LLMClient()
    try:
        agent=PlanAndSolveAgent(llm)
        question = "I have a bottle of water now. Today I drink half of it. Tomorrow I refill it and then drink 1/3 of it. The day next tomorrow I drink half of the left water. How much water left at that time?"
        agent.run(question)
    except ValueError as e:
        print(e)
