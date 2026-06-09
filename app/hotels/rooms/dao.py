from datetime import date

from app.dao.base import BaseDAO
from app.hotels.models import Hotels
from app.hotels.rooms.models import Rooms
from app.bookings.models import Bookings
from app.database import async_session_maker, engine
from sqlalchemy import select, func, and_, or_



class RoomsDAO(BaseDAO):
    model = Rooms

    @classmethod
    async def get_rooms_by_hotel_id(cls, hotel_id: int, date_from: date, date_to: date):
        async with async_session_maker() as session:
            booked_rooms = select(Bookings).join(
                Rooms, Bookings.room_id == Rooms.id
            ).where(
                and_(
                    Rooms.hotel_id == hotel_id,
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

            rooms_left = select(
                Rooms.id.label("room_id"),
                (Rooms.quantity - func.count(booked_rooms.c.room_id)).label("rooms_left")
            ).select_from(Rooms).join(
                booked_rooms, booked_rooms.c.room_id == Rooms.id, isouter=True
            ).where(
                Rooms.hotel_id == hotel_id
            ).group_by(
                Rooms.id, Rooms.quantity
            ).cte("rooms_left")

            total_days = (date_to - date_from).days

            rooms = select(
                Rooms.id,
                Rooms.hotel_id,
                Rooms.name,
                Rooms.description,
                Rooms.services,
                Rooms.price,
                Rooms.quantity,
                Rooms.image_id,
                (Rooms.price * total_days).label("total_cost"),
                rooms_left.c.rooms_left
                ).select_from(Rooms).join(
                    rooms_left, rooms_left.c.room_id == Rooms.id
                ).where(
                    Rooms.hotel_id == hotel_id
                )
            
            print("SQL:", rooms.compile(engine, compile_kwargs={"literal_binds": True}))
            result = await session.execute(rooms)
            return result.mappings().all()