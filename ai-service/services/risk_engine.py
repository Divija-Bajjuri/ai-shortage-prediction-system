# services/risk_engine.py

def adjust_risk(shortage_probability, weather_data):
    """
    Adjust the XGBoost shortage probability using live weather conditions.

    Parameters:
        shortage_probability (float): Probability returned by XGBoost (0-1)
        weather_data (dict): Output from weather_service.py

    Returns:
        dict: Adjusted probability, risk level, and reasons
    """

    adjusted_probability = shortage_probability
    reasons = []

    if not weather_data.get("success", False):
        return {
            "adjusted_probability": round(shortage_probability, 4),
            "risk_level": (
                "HIGH" if shortage_probability >= 0.7
                else "MEDIUM" if shortage_probability >= 0.4
                else "LOW"
            ),
            "reasons": ["Weather information unavailable."]
        }

    rainfall = weather_data["rainfall"]
    temperature = weather_data["temperature"]
    humidity = weather_data["humidity"]
    wind_speed = weather_data["wind_speed"]

    # Heavy rainfall
    if rainfall >= 50:
        adjusted_probability += 0.10
        reasons.append("Heavy rainfall may disrupt production and transport.")

    # Heat wave
    if temperature >= 40:
        adjusted_probability += 0.08
        reasons.append("Very high temperature may reduce crop productivity.")

    # Strong winds
    if wind_speed >= 40:
        adjusted_probability += 0.05
        reasons.append("Strong winds may damage crops and logistics.")

    # Very high humidity
    if humidity >= 90:
        adjusted_probability += 0.05
        reasons.append("High humidity increases disease and spoilage risk.")

    # Keep probability between 0 and 1
    adjusted_probability = max(0, min(adjusted_probability, 1))

    if adjusted_probability >= 0.70:
        risk = "HIGH"
    elif adjusted_probability >= 0.40:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    if not reasons:
        reasons.append("Current weather conditions are stable.")

    return {
        "adjusted_probability": round(adjusted_probability, 4),
        "risk_level": risk,
        "reasons": reasons
    }


if __name__ == "__main__":

    sample_weather = {
        "success": True,
        "temperature": 42,
        "humidity": 95,
        "rainfall": 60,
        "wind_speed": 45
    }

    result = adjust_risk(0.62, sample_weather)

    print(result)