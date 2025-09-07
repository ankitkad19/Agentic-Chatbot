from langchain_openai import ChatOpenAI
from langchain.tools import tool
import requests

from langchain_community.tools import DuckDuckGoSearchRun 
from langchain_groq import ChatGroq
#search_tool = DuckDuckGoSearchRun()

# result=search_tool.invoke("news in india today ")

# print(result)

import os
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
	api_key=os.environ.get("GROQ_API_KEY"),
	model="llama3-70b-8192"
)
result = llm.invoke("hi")
print(result)