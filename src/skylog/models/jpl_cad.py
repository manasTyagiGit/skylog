from datetime import datetime
from pydantic import BaseModel, PositiveFloat, field_validator, model_validator
from typing import Optional, Any

class CloseApproachModel(BaseModel) :
    des: str
    orbit_id: int
    jd: float
    cd: datetime
    dist: PositiveFloat
    dist_min: PositiveFloat
    dist_max: PositiveFloat
    v_rel: float
    v_inf: float
    t_sigma_f: str
    h: Optional[float]

    @field_validator("cd", mode="before")
    @classmethod
    def validate_cd(cls, cd) :
        if isinstance(cd, str) :        # Parsed datetime                    
            return datetime.strptime(cd, "%Y-%b-%d %H:%M")

        # If None or already datetime
        return cd
class Signature(BaseModel) :
    source: str = "NASA/JPL SBDB Close Approach Data API"
    version: str

class CADModel(BaseModel) :
    signature: Signature
    count: int
    total: int
    fields:list[str]
    data: list[CloseApproachModel]

    @model_validator(mode="before")
    @classmethod
    def addFieldsToData(cls, rawData: Any) -> Any:
        if isinstance(rawData, dict):
            fields = rawData.get("fields")
            data = rawData.get("data")

            # If fields exist, and data exists (not None), and the data is actually a list
            if fields and data and isinstance(data, list) :
                # If length of data list > 0 and the data[data] is also a list
                if len(data) > 0 and isinstance(data[0], list):
                    # List comprehension for zipping fields with data[data] to form a list of dicts for data
                    rawData["data"] = [dict(zip(fields, row)) for row in data]
                
        return rawData