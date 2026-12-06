"""
Goal : A skylog package with clients for JPL Close-Approach, JPL Sentry, SILSO, SWPC and the Exoplanet Archive. One
request at a time, a User-Agent with your email, retries with backoff, Pydantic models that turn JPL's string
numbers into numbers, raw JSON saved with the time you fetched it.

## Objectives:

1. Learn UV and python based project structure and what each file does [Done]
2. Understand .toml, and venv concepts [Done]
3. How to work with relative paths in python
"""

from typing import Any
from skylog.options import *
import requests
import json
from tenacity import retry, stop_after_attempt, stop_after_delay, wait_exponential, retry_if_exception

def retry_caller(exception: Exception) -> bool :
    ## We do not want to retry on status_code = 401, or 400
    if isinstance(exception, requests.exceptions.HTTPError) :
        if exception.response.status_code in (400, 401) :
            return False

        return True

    ## We want to retry on transient connection errors
    if isinstance(exception, (requests.exceptions.ConnectionError, requests.exceptions.Timeout)) :
        return True

    return False

## SAVE JPL DATA INTO AN OUTPUT FILE ##
def saveJPLData(data: dict[str, Any]) -> bool:
    try :
        with open(SAVE_FILE_PATH, "w") as file :
            json.dump(data, file, indent=JSON_INDENT)

        print(f"Data has been retrived and saved at file : {SAVE_FILE_PATH}")

        return True

    except OSError as e :
        print(f"Error in file operation, error : {e}")
        return False

## GET JPL DATA VIA REQUESTS() LIBRARY ##
@retry(stop=stop_after_attempt(3) | stop_after_delay(JPL_API_TIMEOUT),
       wait=wait_exponential(min=JPL_API_MIN_WAIT, max=JPL_API_MAX_WAIT, multiplier=JPL_RETRY_EXP_MULTIPLIER),
       retry=retry_if_exception(retry_caller),
       reraise=True)
def getJPLData() -> dict[str, Any]:
    response = requests.get(
        JPL_API_URL_BASE, 
        params=JPL_API_PARAMS,
        timeout=JPL_API_TIMEOUT
    )

    ## Checking status, returns None if successful, raises HTTPError if unsuccessful
    response.raise_for_status()

    ## Convert to json encoded data
    response_json_data = response.json()

    return response_json_data

##  MAIN HERE  ##
def main() :
    
    try:
        data = getJPLData()
        saveJPLData(data)
    
    except Exception as e :
        print(e)

if __name__ == "__main__" : 
    main()