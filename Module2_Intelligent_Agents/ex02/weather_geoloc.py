
import requests


def get_coordinates(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()

        data = response.json()

        if not data.get("results"):
            print("Error: City not found.")
            return None

        location = data["results"][0]

        latitude = location["latitude"]
        longitude = location["longitude"]

        return latitude, longitude

    except requests.exceptions.RequestException as e:
        print("Geolocation API Error:", e)
        return None

    except (KeyError, TypeError, ValueError) as e:
        print("Invalid location data:", e)
        return None


def get_weather(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "cloud_cover",
            "wind_speed_10m"
        ]
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()

        data = response.json()
        current = data["current"]

        print("\nThe current weather is:")
        print(f"- temperature(C): {current['temperature_2m']}")
        print(f"- humidity: {current['relative_humidity_2m']}%")
        print(f"- cloud: {current['cloud_cover']}%")
        print(f"- wind: {current['wind_speed_10m']} km/h")

    except requests.exceptions.RequestException as e:
        print("Weather API Error:", e)

    except (KeyError, TypeError, ValueError) as e:
        print("Invalid weather data:", e)


def main():
    city = input("Location?: ").strip()

    if not city:
        print("Error: Please enter a city name.")
        return

    coordinates = get_coordinates(city)

    if coordinates is None:
        return

    latitude, longitude = coordinates

    get_weather(latitude, longitude)


if __name__ == "__main__":
    main()
