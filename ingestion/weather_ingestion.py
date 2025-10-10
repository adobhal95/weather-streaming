import json
import requests
from azure.eventhub import EventData
from azure.eventhub import EventHubProducerClient


class WeatherData:
    def __init__(
        self,
        weather_api_key: str,
        event_hub_name: str,
        event_hub_namespace: str,
        credential,
    ):
        self.producer = EventHubProducerClient(
            fully_qualified_namespace=event_hub_namespace,
            eventhub_name=event_hub_name,
            credential=credential,
        )
        self.weather_api_key = weather_api_key
        self.base_url = "http://api.weatherapi.com/v1"

    def handle_api_response(self, response, fn_name):
        """
        Handles the response from the API
        """
        if response.status_code != 200:
            return f"Error_{fn_name}: {response.status_code} - {response.text}"
        return response.json()

    def get_current_weather_data(self, location: str, aqi: str = "yes"):
        """
        Returns current weather and air quality data for a given location
        """
        url = f"{self.base_url}/current.json"
        params = {"key": self.weather_api_key, "q": location, "aqi": aqi}
        response = requests.get(url, params=params)
        return self.handle_api_response(response, "get_current_weather_data")

    def get_forecast_weather(self, location: str, aqi: str = "yes", days: int = 1):
        """
        Returns forecast weather data for a given location
        """
        url = f"{self.base_url}/forecast.json"
        params = {"key": self.weather_api_key, "q": location, "days": days, "aqi": aqi}
        response = requests.get(url, params=params)
        return self.handle_api_response(response, "get_forecast_weather")

    def get_weather_alert(self, location: str, alerts: str = "yes"):
        """
        Returns alerts and warnings issued by government agencies for a given location
        """
        url = f"{self.base_url}/alerts.json"
        params = {"key": self.weather_api_key, "q": location, "alerts": alerts}
        response = requests.get(url, params=params)
        return self.handle_api_response(response, "get_weather_alert")

    # flatten and merge data
    def flatten_data(self, current_weather, forecast_weather, weather_alert):
        """
        Flattens and merges the data from the three API calls
        """
        location = current_weather.get("location", {})
        weather = current_weather.get("current", {})
        condition = weather.get("condition", {})
        air_quality = weather.get("air_quality", {})
        forecast = forecast_weather.get("forecast", {}).get("forecastday", [])
        alerts_list = weather_alert.get("alerts", {}).get("alert", [])

        flattened_data = {
            "city": location.get("name"),
            "region": location.get("region"),
            "country": location.get("country"),
            "lat": location.get("lat"),
            "lon": location.get("lon"),
            "localtime": location.get("localtime"),
            "temp_c": weather.get("temp_c"),
            "is_day": weather.get("is_day"),
            "condition_text": condition.get("text"),
            "condition_icon": condition.get("icon"),
            "wind_kph": weather.get("wind_kph"),
            "wind_degree": weather.get("wind_degree"),
            "wind_dir": weather.get("wind_dir"),
            "pressure_in": weather.get("pressure_in"),
            "precip_in": weather.get("precip_in"),
            "humidity": weather.get("humidity"),
            "cloud": weather.get("cloud"),
            "feelslike_c": weather.get("feelslike_c"),
            "uv": weather.get("uv"),
            "air_quality": {
                "co": air_quality.get("co"),
                "no2": air_quality.get("no2"),
                "o3": air_quality.get("o3"),
                "so2": air_quality.get("so2"),
                "pm2_5": air_quality.get("pm2_5"),
                "pm10": air_quality.get("pm10"),
                "us-epa-index": air_quality.get("us-epa-index"),
                "gb-defra-index": air_quality.get("gb-defra-index"),
            },
            "alerts": [
                {
                    "headline": alert.get("headline"),
                    "severity": alert.get("severity"),
                    "category": alert.get("category"),
                    "certainty": alert.get("certainty"),
                    "event": alert.get("event"),
                    "description": alert.get("description"),
                    "instruction": alert.get("instruction"),
                    "effective": alert.get("effective"),
                    "expires": alert.get("expires"),
                }
                for alert in alerts_list
            ],
            "forecast": [
                {
                    "date": day.get("date"),
                    "maxtemp_c": day.get("day", {}).get("maxtemp_c"),
                    "mintemp_c": day.get("day", {}).get("mintemp_c"),
                    "avgtemp_c": day.get("day", {}).get("avgtemp_c"),
                    "condition": day.get("day", {}).get("condition"),
                }
                for day in forecast
            ],
        }
        return flattened_data

    def send_weather_event(self, data):
        """
        Sends weather data to the event hub
        """
        event = EventData(json.dumps(data))
        batch = self.producer.create_batch()
        batch.add(event)
        self.producer.send_batch(batch)
        print("Data sent to event hub")
