import os
from dotenv import load_dotenv
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from pydantic import BaseModel, Field
import requests
from langchain.memory import ConversationBufferWindowMemory
from langchain.agents import create_react_agent, AgentExecutor
from langchain.prompts import PromptTemplate

load_dotenv()

duckduckgo_search = DuckDuckGoSearchRun()


@tool
def get_weather_DATA(city: str) -> str:
    """this function fetched current weather data for given city"""
    url = f"http://api.weatherstack.com/current?access_key=65c679b11a15670433f4592a9728919e&query={city}"
    respons = requests.get(url)
    return respons.json()


@tool
def search_flights(
    origin: str, destination: str, departure_date: str, return_date: str
) -> str:
    """
    Searches for flight options.
    Args:
        origin (str): The 3-letter airport code for the origin city (e.g., 'DEL').
        destination (str): The 3-letter airport code for the destination city (e.g., 'GOI').
        departure_date (str): The departure date in 'YYYY-MM-DD' format.
        return_date (str): The return date in 'YYYY-MM-DD' format.
    """
    if not all([origin, destination, departure_date, return_date]):
        return "Missing one or more required parameters: origin, destination, departure_date, return_date."
    api_key = os.environ.get("AVIATIONSTACK_API_KEY")
    url = f"http://api.aviationstack.com/v1/flights?access_key={api_key}&dep_iata={origin}&arr_iata={destination}&flight_date={departure_date}"
    response = requests.get(url)
    if response.status_code != 200:
        return "Error fetching flight data."
    data = response.json()
    flights = data.get("data", [])
    if not flights:
        return "No flights found for the given criteria."
    results = []
    for flight in flights[:3]:
        airline = flight.get("airline", {}).get("name", "Unknown Airline")
        flight_number = flight.get("flight", {}).get("iata", "N/A")
        dep_time = flight.get("departure", {}).get("scheduled", "N/A")
        arr_time = flight.get("arrival", {}).get("scheduled", "N/A")
        results.append(
            f"{airline} {flight_number}: Departs {dep_time}, Arrives {arr_time}"
        )
    return "\n".join(results)


@tool
def search_hotels(
    city: str, check_in_date: str, check_out_date: str, num_adults: int
) -> str:
    """
    Searches for hotel accommodations in a given city.
    Args:
        city (str): The city to search for hotels in.
        check_in_date (str): The check-in date in 'YYYY-MM-DD' format.
        check_out_date (str): The check-out date in 'YYYY-MM-DD' format.
        num_adults (int): The number of adults staying.
    """
    # Mocked response
    return (
        "1. Taj Exotica Resort & Spa: 5-star, Price: ₹25000/night, Rating: 4.8/5. Features: Private beach, pool.\n"
        "2. The Leela Goa: 5-star, Price: ₹22000/night, Rating: 4.7/5. Features: Golf course, spa.\n"
        "3. Goa Marriott Resort & Spa: 4-star, Price: ₹15000/night, Rating: 4.5/5. Features: Casino, sea view."
    )


llm = ChatGroq(api_key=os.environ.get("GROQ_API_KEY"), model="llama3-70b-8192")

react_prompt_with_memory_template = """
You are an expert travel assistant AI. You answer user queries about flights and weather for cities using the following tools:

{tools}
Tool names: {tool_names}

Use this format to answer:

Question: the input question you must answer
Thought: think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (repeat Thought/Action/Action Input/Observation as needed)
Thought: I now know the final answer
Final Answer: the answer to the original question

--- Tool Usage Rules ---
- Use `duckduckgo_search` to look up facts or codes (e.g., airport codes).
- Use `get_weather_DATA` with a city name to get weather.
- Use `search_flights` with Action Input as four separate fields: origin, destination, departure_date, return_date. Example:
    Action Input: origin="DEL", destination="GOI", departure_date="2025-09-27", return_date="2025-10-02"

Begin!

Previous conversation history:
{chat_history}

New input: {input}
Thought:{agent_scratchpad}
"""

prompt_template = PromptTemplate(
    input_variables=[
        "agent_scratchpad",
        "input",
        "chat_history",
        "tools",
        "tool_names",
    ],
    template=react_prompt_with_memory_template,
)

agent = create_react_agent(
    llm=llm,
    tools=[duckduckgo_search, get_weather_DATA, search_flights],
    prompt=prompt_template,
)

memory = ConversationBufferWindowMemory(
    k=3, memory_key="chat_history", input_key="input"
)


agent_executor = AgentExecutor(
    agent=agent,
    tools=[duckduckgo_search, get_weather_DATA, search_flights],
    verbose=True,
    memory=memory,
    handle_parsing_errors=True,
)

# Helper function to search for flights between two cities by name
import re


def extract_iata_code(text):
    match = re.search(r"IATA code.*?([A-Z]{3})", text)
    if match:
        return match.group(1)
    # Try alternate pattern
    match = re.search(r"\b([A-Z]{3})\b", text)
    return match.group(1) if match else None


def find_flights_between_cities(
    origin_city, destination_city, departure_date, return_date
):
    origin_code_text = duckduckgo_search.invoke(f"{origin_city} airport code")
    destination_code_text = duckduckgo_search.invoke(f"{destination_city} airport code")
    origin = extract_iata_code(origin_code_text)
    destination = extract_iata_code(destination_code_text)
    if not origin or not destination:
        return f"Could not find IATA codes for {origin_city} or {destination_city}."
    return search_flights(
        origin=origin,
        destination=destination,
        departure_date=departure_date,
        return_date=return_date,
    )


# Example usage:
# print(find_flights_between_cities("Kanpur", "Goa", "2025-09-27", "2025-10-02"))
