import argparse
import csv
import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    97: "Heavy thunderstorm",
    99: "Thunderstorm with heavy hail",
}

API_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_forecast(latitude, longitude, timezone="Asia/Kolkata", days=7):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,weather_code",
        "hourly": "temperature_2m,precipitation_probability,wind_speed_10m,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
        "timezone": timezone,
        "forecast_days": max(1, min(16, int(days))),
    }
    url = f"{API_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "DatheonWeatherCLI/1.0"})

    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = resp.read().decode("utf-8")

    data = json.loads(payload)
    if isinstance(data, dict) and data.get("error"):
        raise RuntimeError(data.get("reason", "Open-Meteo API returned an error."))
    return data


def describe_weather(code):
    return WMO_CODES.get(code, f"Unknown code ({code})")


def export_hourly_csv(data, output_path):
    hourly = data.get("hourly", {})
    times = hourly.get("time", [])
    temps = hourly.get("temperature_2m", [])
    probs = hourly.get("precipitation_probability", [])
    winds = hourly.get("wind_speed_10m", [])
    codes = hourly.get("weather_code", [])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "temperature_c", "precip_prob_pct", "wind_kmh", "weather_code", "condition"])
        for i, t in enumerate(times):
            code = codes[i] if i < len(codes) else None
            writer.writerow([
                t,
                temps[i] if i < len(temps) else "",
                probs[i] if i < len(probs) else "",
                winds[i] if i < len(winds) else "",
                code if code is not None else "",
                describe_weather(code) if code is not None else "",
            ])


def print_summary(data, city_label):
    current = data.get("current", {})
    cur_code = current.get("weather_code")

    print(f"Location: {city_label} ({data.get('latitude')}, {data.get('longitude')})")
    print(f"Timezone: {data.get('timezone')}")
    print(
        "Current: "
        f"{current.get('temperature_2m')} C | "
        f"Feels like {current.get('apparent_temperature')} C | "
        f"Humidity {current.get('relative_humidity_2m')}% | "
        f"Wind {current.get('wind_speed_10m')} km/h | "
        f"{describe_weather(cur_code)}"
    )

    daily = data.get("daily", {})
    dates = daily.get("time", [])
    tmax = daily.get("temperature_2m_max", [])
    tmin = daily.get("temperature_2m_min", [])
    rain = daily.get("precipitation_sum", [])
    dcodes = daily.get("weather_code", [])

    print("\nDaily Forecast:")
    print(f"{'Date':<12} {'Min':>6} {'Max':>6} {'Rain(mm)':>9}  Condition")
    print("-" * 62)
    for i, d in enumerate(dates):
        code = dcodes[i] if i < len(dcodes) else None
        print(
            f"{d:<12} "
            f"{tmin[i] if i < len(tmin) else '-':>6} "
            f"{tmax[i] if i < len(tmax) else '-':>6} "
            f"{rain[i] if i < len(rain) else '-':>9}  "
            f"{describe_weather(code) if code is not None else '-'}"
        )


def parse_args():
    parser = argparse.ArgumentParser(description="Fetch Open-Meteo weather forecast and export CSV.")
    parser.add_argument("--city", default="Jaipur", help="Display label for the location")
    parser.add_argument("--lat", type=float, default=26.9124, help="Latitude")
    parser.add_argument("--lon", type=float, default=75.7873, help="Longitude")
    parser.add_argument("--timezone", default="Asia/Kolkata", help="IANA timezone")
    parser.add_argument("--days", type=int, default=7, help="Forecast days (1-16)")
    parser.add_argument("--out", default="weather_forecast.csv", help="Output CSV file path")
    return parser.parse_args()


def main():
    args = parse_args()
    out_path = Path(__file__).resolve().parent / args.out

    try:
        data = fetch_forecast(args.lat, args.lon, timezone=args.timezone, days=args.days)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, RuntimeError) as exc:
        print(f"Error fetching weather data: {exc}")
        return

    print_summary(data, args.city)
    export_hourly_csv(data, out_path)
    print(f"\nSaved hourly CSV to: {out_path}")


if __name__ == "__main__":
    main()