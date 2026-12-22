from datetime import date
from pydantic import BaseModel, Field

class MarketBar(BaseModel):
    trade_date: date
    ticker: str
    open_price: float = Field(gt=0)
    high_price: float = Field(gt=0)
    low_price: float = Field(gt=0)
    close_price: float = Field(gt=0)
    adj_close: float = Field(gt=0)
    volume: int = Field(ge=0)
