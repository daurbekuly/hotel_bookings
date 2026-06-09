from datetime import date

from pydantic import BaseModel


class SBooking(BaseModel):
    room_id: int
    user_id: int
    date_from: date
    date_to: date
    price: float
    total_cost: float
    total_days: int
    image_id: int
    room_name: str
    room_description: str
    room_services: list


    model_config = {
        "from_attributes": True
    }