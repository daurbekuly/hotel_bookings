from datetime import date

from app.bookings.models import Bookings
from app.dao.base import BaseDAO
from app.hotels.models import Hotels
from app.hotels.rooms.models import Rooms

from app.database import async_session_maker, engine
from sqlalchemy import select, func, and_, or_

class HotelsDAO(BaseDAO):
    model = Hotels

    @classmethod
    async def get_hotels_by_location(cls, location: str, date_from: date, date_to: date):
        async with async_session_maker() as session:
            booked_rooms = select(Bookings).join(
                Rooms, Bookings.room_id == Rooms.id
            ).join(
                Hotels, Hotels.id == Rooms.hotel_id
            ).where(
                and_(
                    Hotels.location == location,
                    or_(
                        and_(
                            Bookings.date_from >= date_from,
                            Bookings.date_from <= date_to
                        ),
                        and_(
                            Bookings.date_from <= date_from,
                            Bookings.date_to > date_from
                        )
                    )
                )
            ).cte("booked_rooms")

            hotels = select(
                Hotels.id,
                Hotels.name,
                Hotels.location,
                Hotels.services,
                Hotels.rooms_quantity,
                Hotels.image_id,
                (Hotels.rooms_quantity - func.count(booked_rooms.c.room_id)).label("rooms_left")
            ).select_from(Hotels).join(
                    Rooms, Rooms.hotel_id == Hotels.id
                ).join(
                    booked_rooms, booked_rooms.c.room_id == Rooms.id, isouter=True
                ).where(
                    Hotels.location == location
                ).group_by(
                    Hotels.id, Rooms.quantity
                ).having(
                    Rooms.quantity - func.count(booked_rooms.c.room_id) > 0
                )
            
            print("SQL:", hotels.compile(engine, compile_kwargs={"literal_binds": True}))

            result = await session.execute(hotels)
            return result.mappings().all()
