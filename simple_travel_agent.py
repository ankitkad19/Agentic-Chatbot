import os
from dotenv import load_dotenv
import requests
import re

# Load API keys from .env file
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
AVIATIONSTACK_API_KEY = os.getenv("AVIATIONSTACK_API_KEY")

# Helper: Get IATA code for a city using DuckDuckGo


def get_iata_code(city):
    url = f"https://duckduckgo.com/?q={city}+airport+IATA+code&format=json"
    # For demo, use DuckDuckGoSearchRun if available, else fallback to requests
    # Here, we use requests for simplicity
    response = requests.get(url)
    text = response.text
    match = re.search(r"IATA code.*?([A-Z]{3})", text)
    if match:
        return match.group(1)
    match = re.search(r"\b([A-Z]{3})\b", text)
    return match.group(1) if match else None


# Get weather data for a city


def get_weather(city):
    url = f"http://api.weatherstack.com/current?access_key=65c679b11a15670433f4592a9728919e&query={city}"
    response = requests.get(url)
    return response.json()


# Search flights between two cities


def search_flights(origin_city, destination_city, departure_date, return_date):
    origin = get_iata_code(origin_city)
    destination = get_iata_code(destination_city)
    if not origin or not destination:
        return f"Could not find IATA codes for {origin_city} or {destination_city}."
    url = f"http://api.aviationstack.com/v1/flights?access_key={AVIATIONSTACK_API_KEY}&dep_iata={origin}&arr_iata={destination}&flight_date={departure_date}"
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


if __name__ == "__main__":
    # Example usage
    print("Weather in Goa:")
    print(get_weather("Goa"))
    print("\nFlights from Kanpur to Goa:")
    print(search_flights("lucknow", "mumbai", "2025-09-27", "2025-10-02"))
