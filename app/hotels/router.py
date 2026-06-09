import asyncio
from datetime import date, datetime

from fastapi import APIRouter, Depends, Query

from app.exceptions import HotelNotFoundException
from app.hotels.dao import HotelsDAO
from fastapi_cache.decorator import cache


router = APIRouter(
    prefix="/hotels", 
    tags=["Hotels"]
)

@router.get("/{location}/")
@cache(expire=60)
async def get_hotels_by_location(
    location: str,
    date_from: date = Query(..., description=f"Например: {datetime.now().date()}"),
    date_to: date = Query(..., description=f"Например: {datetime.now().date()}"),
):
    await asyncio.sleep(3)
    hotels = await HotelsDAO.get_hotels_by_location(
        location=location,
        date_from=date_from,
        date_to=date_to
    )
    if not hotels:
        raise HotelNotFoundException()
    return hotels



