### OPTIONS ###

JPL_API_URL_BASE = "https://ssd-api.jpl.nasa.gov/cad.api"
JPL_API_LIMIT = 100

JPL_API_PARAMS = {
                    'limit' : JPL_API_LIMIT
                    }

JPL_API_TIMEOUT = 15
JPL_API_MIN_WAIT = 2
JPL_API_MAX_WAIT = 10
JPL_RETRY_EXP_MULTIPLIER = 1

SAVE_FILE_PATH_RAW = "/home/manas_tyagi/Workspace/skylog/output_data/raw/jpl_data.json"
SAVE_FILE_PATH_REFINE = "/home/manas_tyagi/Workspace/skylog/output_data/refine/jpl_data.json"
JSON_INDENT = 4

LOG_FILE_PATH = "/home/manas_tyagi/Workspace/skylog/logs/"

### OPTIONS END ###