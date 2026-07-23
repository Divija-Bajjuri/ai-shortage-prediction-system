import requests
from services.state_coordinates import STATE_COORDINATES


def get_weather(state):
    """
    Fetch live weather data for a given Indian state using Open-Meteo.
    """

    if state not in STATE_COORDINATES:
        return {
            "success": False,
            "message": f"State '{state}' not found."
        }

    latitude, longitude = STATE_COORDINATES[state]

    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}"
        f"&longitude={longitude}"
        f"&current=temperature_2m,relative_humidity_2m,rain,wind_speed_10m"
    )

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        current = data["current"]

        return {
            "success": True,
            "state": state,
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "rainfall": current["rain"],
            "wind_speed": current["wind_speed_10m"]
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }


if __name__ == "__main__":
    weather = get_weather("Telangana")
    print(weather)