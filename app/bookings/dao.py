
from sqlalchemy import insert, select, and_, or_, func

from app.bookings.models import Bookings
from app.dao.base import BaseDAO
from app.database import async_session_maker
from app.hotels.rooms.models import Rooms
from app.database import engine, async_session_maker
from sqlalchemy import select, and_, or_, func, delete


class BookingDAO(BaseDAO):
    model = Bookings

    @classmethod
    async def find_users_bookings(cls, user_id: int):
        async with async_session_maker() as session:

            bookings = select(
                    Bookings.room_id, 
                    Bookings.user_id,
                    Bookings.date_from, 
                    Bookings.date_to, 
                    Bookings.price, 
                    Bookings.total_cost, 
                    Bookings.total_days,
                    Rooms.image_id,
                    Rooms.name.label("room_name"),
                    Rooms.description.label("room_description"),
                    Rooms.services.label("room_services"),
                ).select_from(Bookings).join(
                    Rooms, Rooms.id == Bookings.room_id
                ).where(
                    Bookings.user_id == user_id
                )
            
            print(bookings.compile(engine, compile_kwargs={"literal_binds": True}))
            result = await session.execute(bookings)
            return result.mappings().all()
            
    @classmethod
    async def add(
        cls,
        user_id: int,
        room_id: int,
        date_from: str,
        date_to: str,          
                  ):
        
        async with async_session_maker() as session:

            booked_rooms = select(Bookings).where(
                and_(
                    Bookings.room_id == room_id,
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

            get_rooms_left = select(
                (Rooms.quantity - func.count(booked_rooms.c.room_id)).label("rooms_left")
                ).select_from(Rooms).join(
                    booked_rooms, booked_rooms.c.room_id == Rooms.id, isouter=True
                ).where(Rooms.id == 1).group_by(
                    Rooms.quantity, booked_rooms.c.room_id
                )
            
            print(get_rooms_left.compile(engine, compile_kwargs={"literal_binds": True}))

            rooms_left = await session.execute(get_rooms_left) 

            rooms_left: int = rooms_left.scalar()

            if rooms_left > 0:
                get_price = select(Rooms.price).filter_by(id = room_id)
                price = await session.execute(get_price)
                price: int = price.scalar()
                add_booking = insert(Bookings).values(
                    room_id=room_id,
                    user_id=user_id,
                    date_from=date_from,
                    date_to=date_to,
                    price=price,
                ).returning(Bookings)
                new_booking = await session.execute(add_booking)
                await session.commit()
                return new_booking.scalar()
            else:
                None

    @classmethod
    async def delete_booking(cls, booking_id: int, user_id: int):
        async with async_session_maker() as session:
            check_query = select(Bookings).where(
                and_(Bookings.id == booking_id, Bookings.user_id == user_id)
            )
            
            result = await session.execute(check_query)
            booking = result.scalar_one_or_none()

            if booking:
                delete_query = delete(Bookings).where(
                and_(Bookings.id == booking_id, Bookings.user_id == user_id)
            )
                await session.execute(delete_query)
                await session.commit()
                return booking
            else:
                return None