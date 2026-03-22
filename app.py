import os
import re
from dotenv import load_dotenv
import google.generativeai as genai
from tools.tools import WikiSearch, WebSearch, Calculator

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-1.5-flash')

available_tools = [
    WikiSearch(name="Wikipedia"),
    WebSearch(name="Web Search"),
    Calculator(name="Calculator")
]

tools_dict = {tool.name: tool for tool in available_tools}
tool_names = ", ".join(tools_dict.keys())

tools_desc = ""
for tool in available_tools:
    if tool.name == "Wikipedia":
        desc = "Useful for querying factual descriptions, history, and encyclopedic knowledge."
    elif tool.name == "Web Search":
        desc = "Useful for searching the internet for the most recent news or general queries."
    else:
        desc = "Useful for evaluating mathematical queries. Must provide numbers and symbols (e.g., '5 + 5')."
    tools_desc += f"- {tool.name}: {desc}\n"

system_prompt = f"""You are an intelligent AI assistant. Use the ReAct (Reasoning and Acting) pattern to solve the user's query.
You have access to the following tools:

{tools_desc}
Provide your response in the following strict format:

Question: the input question you must answer
Thought: you should always think about what to do next
Action: the action to take, should be exactly one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation cycle can repeat up to 5 times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!
"""

class ReActAgent:
    def __init__(self, system_prompt, tools_dict, max_iterations=5):
        self.system_prompt = system_prompt
        self.tools = tools_dict
        self.max_iterations = max_iterations

    def run(self, query):
        print(f"\n[Agent Started] Question: {query}\n")
        
        current_prompt = self.system_prompt + f"\nQuestion: {query}\n"
        
        for iteration in range(1, self.max_iterations + 1):
            print(f"--- Iteration {iteration} ---")
            
            response = model.generate_content(current_prompt, generation_config={"stop_sequences": ["Observation:"]})
            text_response = response.text.strip()
            
            print(f"{text_response}")
            
            current_prompt += text_response + "\n"
            
            if "Final Answer:" in text_response:
                print("\n[Agent Finished Successfully]")
                break
                
            action_match = re.search(r"Action:\s*(.*)", text_response)
            action_input_match = re.search(r"Action Input:\s*(.*)", text_response)
            
            if action_match and action_input_match:
                action = action_match.group(1).strip()
                action_input = action_input_match.group(1).strip()
                
                print(f"  => [Executing Tool] '{action}' with input: '{action_input}'")
                
                if action in self.tools:
                    try:
                        observation = str(self.tools[action].run(action_input))
                    except Exception as e:
                        observation = f"Error executing tool: {e}"
                else:
                    observation = f"Error: Tool '{action}' not found. Please strictly use one of: {tool_names}"
                
                print(f"  => [Observation]: {observation[:200]}...\n")
                current_prompt += f"Observation: {observation}\n"
                
            else:
                error_msg = "Observation: Formatting error - could not find Action or Action Input. Please make sure you use the exact format requested or provide a Final Answer."
                print(f"  => [{error_msg}]\n")
                current_prompt += error_msg + "\n"
                
        else:
            print(f"\n[Agent Stopped] Reached maximum iterations ({self.max_iterations}).")

if __name__ == "__main__":
    agent = ReActAgent(system_prompt, tools_dict, max_iterations=5)
    
    print("Welcome to the ReAct Agent! Type 'quit' to exit.")
    while True:
        user_query = input("\nEnter your query: ")
        if user_query.lower() in ['quit', 'exit']:
            break
            
        agent.run(user_query)