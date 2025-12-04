from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts.prompt import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from typing import Optional
import os
import subprocess

load_dotenv()
llm = ChatGoogleGenerativeAI(model='gemini-2.0-flash')

class PowerShellHelper(BaseModel):
    flag: bool = Field(..., description="True if it is a correct description of the PowerShell command")
    com: Optional[str] = Field(None, description="Send command to user if flag == true")

output_parser = PydanticOutputParser(pydantic_object=PowerShellHelper)

def scan_directory(path: str) -> str:
    items = os.listdir(path)
    folders = [f for f in items if os.path.isdir(os.path.join(path, f))]
    return f"Folders in {path}: {', '.join(folders)}"

prompt = """
Your task is the following:
    1. Determine whether the following description refers to a real PowerShell command.
    2. Analyze the input: "{user_description}"
    3. If the description is correct, return the matching PowerShell command.

    {format_isntructions}
"""

prompt_template = PromptTemplate(
    template=prompt,
    partial_variables={'format_isntructions': output_parser.get_format_instructions()},
    input_variables=['user_description']
)

chain = prompt_template | llm | output_parser

def run_powershell_command(command: str):
    subprocess.run(["powershell", "-command", command], shell=True)

while True:
    u_recuest = input("Request: ")
    result = chain.invoke(input={"user_description": u_recuest})

    if result.flag and result.com:
        confirm = input(f"Run this command? {result.com} [y/n]: ").lower()
        if confirm == 'y':
            run_powershell_command(result.com)
    else:
        print("Incorrect description")

    print(result)