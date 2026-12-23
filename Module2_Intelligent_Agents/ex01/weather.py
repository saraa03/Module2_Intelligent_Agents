
import requests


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
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()
        current = data["current"]

        print("\nThe current weather for this location is:")
        print(f"- temperature(C): {current['temperature_2m']}")
        print(f"- humidity: {current['relative_humidity_2m']}%")
        print(f"- cloud: {current['cloud_cover']}%")
        print(f"- wind: {current['wind_speed_10m']} km/h")

    except requests.exceptions.RequestException as e:
        print("API Error:", e)

    except (KeyError, TypeError, ValueError):
        print("Error: Invalid weather data received.")


def main():
    try:
        latitude = float(input("Latitude?: "))
        longitude = float(input("Longitude?: "))

        if not -90 <= latitude <= 90:
            print("Error: Latitude must be between -90 and 90.")
            return

        if not -180 <= longitude <= 180:
            print("Error: Longitude must be between -180 and 180.")
            return

        get_weather(latitude, longitude)

    except ValueError:
        print("Error: Please enter valid numbers.")


if __name__ == "__main__":
    main()
