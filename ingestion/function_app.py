import azure.functions as func
import logging
from datetime import datetime
from azure.identity import DefaultAzureCredential
from weather_ingestion import WeatherData
from azure.eventhub import EventHubProducerClient, EventData
from azure.keyvault.secrets import SecretClient

app = func.FunctionApp()


def ingest_weather_data(weather: WeatherData, Location="london"):
    """
    ingest data from the weather api and merge them
    """
    # get current,forecast,alerts
    try:
        current_time = datetime.now()
        logging.info(f"Processing weather data at {current_time}")
        weather_data = weather.get_current_weather_data(Location)
        logging.info("current weather data fetched")
        forecast_weather = weather.get_forecast_weather(Location)
        logging.info("forecast weather data fetched")
        weather_alert = weather.get_weather_alert(Location)
        logging.info("weather alerts data fetched")
        # merge the data
        merged_data = weather.flatten_data(
            weather_data, forecast_weather, weather_alert
        )
        logging.info("data merged")
        weather.send_weather_event(merged_data)
        logging.info("data merged")
    except Exception as e:
        logging.info(f"Error in fetching data from weather api: {str(e)}")
        raise e


@app.timer_trigger(
    schedule="*/30 * * * * *",
    arg_name="myTimer",
    run_on_startup=False,
    use_monitor=False,
)
def weather_api_ingestion_fn(myTimer: func.TimerRequest) -> None:
    if myTimer.past_due:
        logging.info("The timer is past due!")
    logging.info("Python timer trigger function executed.")
    # will retrieve managed identity for the function app
    # this identity will be used to authenticate with event hub and key vault
    credential = DefaultAzureCredential()
    # event hub config
    EVENT_HUB_NAME = "weatherstreamingeventhub"
    # hostname
    EVENT_HUB_NAMESPACE = "weatherapistreamingnamespace.servicebus.windows.net"

    # 1️⃣ Connect to Key Vault
    key_vault_url = "https://kv-weather-data-stream.vault.azure.net/"
    secret_client = SecretClient(vault_url=key_vault_url, credential=credential)
    weather_api_key = secret_client.get_secret("weatherapikey").value

    weather = WeatherData(
        weather_api_key=weather_api_key,
        event_hub_name=EVENT_HUB_NAME,
        event_hub_namespace=EVENT_HUB_NAMESPACE,
        credential=credential,
    )

    ingest_weather_data(weather)
