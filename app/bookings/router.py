from datetime import date

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from app.bookings.dao import BookingDAO
from app.bookings.schemas import SBooking
from app.database import async_session_maker
from app.bookings.models import Bookings
from app.exceptions import BookingNotFoundException, RoomCannotBeBookedException
from app.users.dependencies import get_current_user
from app.users.models import Users

router = APIRouter(
    prefix="/bookings", 
    tags=["Bookings"]
)

@router.get("")
async def get_bookings(user: Users = Depends(get_current_user)) -> list[SBooking]:
    bookings = await BookingDAO.find_users_bookings(user_id=user.id)
    if not bookings:
        raise BookingNotFoundException()
    return bookings

@router.post("/add_booking")
async def add_booking(
    room_id: int,
    date_from: date,
    date_to: date,
    user: Users = Depends(get_current_user),
):
    booking = await BookingDAO.add(user.id, room_id, date_from, date_to)
    if not booking:
        raise RoomCannotBeBookedException()
    return booking

@router.delete("/{booking_id}")
async def delete_booking(booking_id: int, user: Users = Depends(get_current_user)):
    booking = await BookingDAO.delete_booking(booking_id, user.id)
    if not booking:
        raise BookingNotFoundException()
    return {"message": "Booking deleted successfully"}