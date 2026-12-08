from datetime import datetime
from pydantic import BaseModel, PositiveFloat
from typing import Optional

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

class Signature(BaseModel) :
    source: str = "NASA/JPL SBDB Close Approach Data API"
    version: str

class CADModel(BaseModel) :
    signature: Signature
    count: int
    total: int
    fields:list[str]
    data: list[CloseApproachModel]
    