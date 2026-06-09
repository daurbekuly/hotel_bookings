from datetime import date

from app.exceptions import RoomNotFoundException
from app.hotels.router import router
from app.hotels.rooms.dao import RoomsDAO


@router.get('/')
async def get_rooms(hotel_id: int, date_from: date, date_to: date):
    rooms = await RoomsDAO.get_rooms_by_hotel_id(
        hotel_id=hotel_id,
        date_from=date_from,
        date_to=date_to
    )
    if not rooms:
        raise RoomNotFoundException()
    return rooms