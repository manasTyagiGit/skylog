import json
from typing import Any

def helper_open_file() -> dict[Any, Any]:
    with open("tests/fixtures/jpl_cad_sample.json") as file :
        response = json.load(file)

    return response

def test_cad_response_has_data():
    response = helper_open_file()
    assert "data" in response
    assert len(response["data"]) > 0

def test_cad_response_has_fields():
    response = helper_open_file()
    assert "fields" in response
    

def test_cad_response_has_count():
    response = helper_open_file()
    assert "count" in response
