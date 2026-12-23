
import os
import requests
from openai import OpenAI, APIError, AuthenticationError, RateLimitError

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

# Read the API key from an environment variable
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise SystemExit(
        "Error: OPENAI_API_KEY environment variable is not set."
    )

client = OpenAI(api_key=api_key)


def ask_llm(question):
    """Use the LLM to identify the city in a weather question."""
    response = client.responses.create(
        model="gpt-6-luna",
        instructions=(
            "You are a weather-question parser. "
            "If the user asks about weather, return only the location name. "
            "If there is no clear location or the question is not about "
            "weather, return exactly: NONE. "
            "Do not add explanations."
        ),
        input=question
    )

    return response.output_text.strip()


def get_coordinates(city):
    try:
        response = requests.get(
            GEOCODING_URL,
            params={
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json"
            },
            timeout=15
        )
        response.raise_for_status()

        results = response.json().get("results", [])

        if not results:
            return None

        location = results[0]
        return location["latitude"], location["longitude"]

    except (requests.RequestException, KeyError, ValueError) as error:
        print("Geolocation error:", error)
        return None


def get_weather(latitude, longitude):
    try:
        response = requests.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": [
                    "temperature_2m",
                    "relative_humidity_2m",
                    "cloud_cover",
                    "wind_speed_10m"
                ]
            },
            timeout=15
        )
        response.raise_for_status()

        return response.json()["current"]

    except (requests.RequestException, KeyError, ValueError) as error:
        print("Weather API error:", error)
        return None


def generate_answer(question, city, weather):
    """Ask the LLM to turn real weather data into a natural answer."""
    prompt = f"""
User question: {question}

Location: {city}

Verified current weather data:
- Temperature: {weather['temperature_2m']} degrees Celsius
- Humidity: {weather['relative_humidity_2m']}%
- Cloud cover: {weather['cloud_cover']}%
- Wind speed: {weather['wind_speed_10m']} km/h

Answer the user's question naturally and clearly.
Use only the weather data provided above.
Do not invent weather information.
"""

    response = client.responses.create(
        model="gpt-6-luna",
        instructions="You are a helpful weather assistant.",
        input=prompt
    )

    return response.output_text


def main():
    print("Weather Bot started!")
    print("Ask me about the weather.")
    print("Type 'exit' to quit.\n")

    while True:
        question = input("Ask?: ").strip()

        if question.lower() in ["exit", "quit", "bye"]:
            print("Goodbye!")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:
            city = ask_llm(question)

            if city.upper() == "NONE":
                print("Sorry, I can only answer weather questions "
                      "with a clear location.")
                continue

            coordinates = get_coordinates(city)

            if coordinates is None:
                print("Sorry, I couldn't find this location.")
                continue

            latitude, longitude = coordinates
            weather = get_weather(latitude, longitude)

            if weather is None:
                print("Sorry, I couldn't get the weather information.")
                continue

            answer = generate_answer(question, city, weather)
            print(answer)

        except AuthenticationError:
            print("Error: Invalid OpenAI API key.")

        except RateLimitError:
            print("Error: API quota or rate limit reached.")

        except APIError as error:
            print("OpenAI API error:", error)

        except Exception as error:
            print("Unexpected error:", error)


if __name__ == "__main__":
    main()
