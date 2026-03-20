import json
import logging
import os
from datetime import datetime, timezone
from decimal import Decimal
import boto3
import urllib.request

logger = logging.getLogger()
logger.setLevel(logging.INFO)

dynamodb = boto3.resource("dynamodb")
ssm = boto3.client("ssm")
table = dynamodb.Table(os.environ["TABLE_NAME"])
_api_key_cache = None

def get_api_key():
    #Podemos cachear la api key
    global _api_key_cache
    if _api_key_cache:
        return _api_key_cache
    response = ssm.get_parameter(
        Name=os.environ["API_KEY_PARAM"],
        WithDecryption=True
    )
    _api_key_cache = response["Parameter"]["Value"]
    return _api_key_cache

def fetch_exchange_rates(api_key):
    url = f"https://v6.exchangerate-api.com/v6/{api_key}/latest/EUR"
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode("utf-8"))
    if data.get("result") != "success":
        raise ValueError(f"API returned error: {data.get('error-type')}")
    return data


def save_to_dynamodb(rates):
    table.put_item(
        Item={
            "base": "EUR",
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "USD": Decimal(str(rates["conversion_rates"]["USD"])),
            "GBP": Decimal(str(rates["conversion_rates"]["GBP"])),
            "YEN": Decimal(str(rates["conversion_rates"]["JPY"])),
        },
    )
    logger.info(
        "Saved rates — USD: %s, GBP: %s, YEN: %s",
        rates["conversion_rates"]["USD"],
        rates["conversion_rates"]["GBP"],
        rates["conversion_rates"]["JPY"]
    )
    
def handler(event, context):
    try: 
        api_key = get_api_key()
        rates = fetch_exchange_rates(api_key=api_key)
        save_to_dynamodb(rates=rates)
        logger.info("Exchange rates saved successfully")
        return {"status": "ok"}
    except Exception as e:
        logger.error("Error: %s", str(e))
        raise