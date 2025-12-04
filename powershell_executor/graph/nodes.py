from typing_extensions import TypedDict
from .graph import powershell_graph_builder
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts.prompt import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
import subprocess

load_dotenv()
llm = ChatGoogleGenerativeAI(model='gemini-2.0-flash')

class PowershellExecutorState(TypedDict):
    request: str
    history: str
    generated_command: str

def powershell_bot(state: PowershellExecutorState) -> dict:
    current_dir = subprocess.run(["powershell", "-command", "Get-Location"], capture_output=True, text=True).stdout.strip()

    react_prompt = f"""You must compose commands for Windows PowerShell to fulfill user's request.

User request: "{state['request']}"
Current directory: "{current_dir}"
Command history:
{state['history']}

Generate next PowerShell command to fulfill the request. Only write the command itself, no quotes.
If done, write: exit"""

    prompt_tempt = PromptTemplate.from_template(react_prompt)
    chain = prompt_tempt | llm | StrOutputParser()
    result = chain.invoke(input={})

    return {
        'generated_command': result
    }

def run_command(state: PowershellExecutorState) -> dict:
    result = subprocess.run(["powershell", "-command", state['generated_command']], shell=True, capture_output=True, text=True).stdout
    return {
        'history': state['history'] + "\n" + state['generated_command'] + '\n' + result,
    }

def is_user_query_satisfied(state: PowershellExecutorState) -> str:
    return 'run_command' if state['generated_command'] != "exit" else "__end__"

agent = powershell_graph_builder(
    state_schema=PowershellExecutorState,
    impl=[
        ("powershell_bot", powershell_bot),
        ("run_command", run_command),
        ("is_user_query_satisfied", is_user_query_satisfied),
    ],
)

compiled_agent = agent.compile()