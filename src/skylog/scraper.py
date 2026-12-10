from typing import Any
from skylog.options import *
import requests
import json
from tenacity import retry, stop_after_attempt, stop_after_delay, wait_exponential, retry_if_exception, \
    before_log, after_log
import logging
from datetime import datetime
from skylog.models.jpl_cad import CADModel
from pydantic import ValidationError

EXEC_TIME = datetime.now()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    filename=f"{LOG_FILE_PATH}/log_{EXEC_TIME}.log"
)

LOGGER = logging.getLogger(__name__)


def retry_caller(exception: Exception) -> bool :
    ## We do not want to retry on status_code = 401, or 400
    if isinstance(exception, requests.exceptions.HTTPError) :
        if exception.response.status_code in (400, 401) :
            LOGGER.info("We have got a Error 400, or 401")
            return False

        return True

    ## We want to retry on transient connection errors
    if isinstance(exception, (requests.exceptions.ConnectionError, requests.exceptions.Timeout)) :
        return True

    return False

## SAVE RAW as-it-is JPL DATA INTO AN OUTPUT FILE ##
def saveJPLRaw(data: dict[str, Any]) -> bool:
    try :
        with open(SAVE_FILE_PATH_RAW, "w") as file :
            json.dump(data, file, indent=JSON_INDENT)

        LOGGER.info(f"Data has been retrived and saved at file : {SAVE_FILE_PATH_RAW}")
        return True

    except OSError as e :
        LOGGER.error(f"Error in file operation for file path {SAVE_FILE_PATH_RAW}, error : {e}")
        return False

## Save Refined data of JPL to a refined folder -> file
def saveJPLRefined(validated: CADModel) -> bool:
    try:
        with open(SAVE_FILE_PATH_REFINE, "w") as file :
            json.dump(validated.model_dump(mode="json"), file, indent=JSON_INDENT)

        LOGGER.info(f"Refined data has also been saved at path: {SAVE_FILE_PATH_REFINE}")
        return True
    except OSError as e:
        LOGGER.error(f"Error in file operation for file path {SAVE_FILE_PATH_REFINE}, error : {e}")
        return False

## GET JPL DATA VIA REQUESTS() LIBRARY ##
@retry(stop=stop_after_attempt(3) | stop_after_delay(JPL_API_TIMEOUT),
       wait=wait_exponential(min=JPL_API_MIN_WAIT, max=JPL_API_MAX_WAIT, multiplier=JPL_RETRY_EXP_MULTIPLIER),
       retry=retry_if_exception(retry_caller),
       reraise=True,
       before=before_log(LOGGER, logging.DEBUG),
       after=after_log(LOGGER, logging.DEBUG))
def getJPLData() -> dict[str, Any]:

    LOGGER.info(f"Calling the API at :: {JPL_API_URL_BASE}")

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
    # Save data into a raw folder as raw\
        saveJPLRaw(data)

    # Validate the date via the model
        validated = CADModel.model_validate(data)        
    # Save the transformed data through a validation model into refine\
        saveJPLRefined(validated)

    except ValidationError as e :
        LOGGER.error(f"Some validation error occured in data due to pydantic : {e}")
        
    except Exception as e :
        LOGGER.error(f"Some error occured :: {e}")
        raise SystemExit(1)

if __name__ == "__main__" : 
    main()