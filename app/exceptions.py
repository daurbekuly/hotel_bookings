from fastapi import HTTPException, status


class BookingException(HTTPException):
    status_code: str = status.HTTP_500_INTERNAL_SERVER_ERROR
    detail: str = "Internal server error"

    def __init__(self):
        super().__init__(
            status_code=self.status_code, 
            detail=self.detail
)


class UserAlreadyExistsException(BookingException):
    status_code = status.HTTP_409_CONFLICT 
    detail = "User already exists"


class IncorrectEmailOrPasswordException(BookingException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Incorrect email or password"


class TokenExpiredException(BookingException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Token expired"


class TokenAbsentException(BookingException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Token is absent"


class IncorrectTokenFormatException(BookingException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Incorrect token format"


class UserIsNotPresentException(BookingException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Token is absent"


class IncorrectTokenFormatException(BookingException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Incorrect token format"


class UserIsNotPresentException(BookingException):
    detail = "User is not present"
    status_code=status.HTTP_401_UNAUTHORIZED

class RoomCannotBeBookedException(BookingException):
    detail = "No available rooms for the selected dates"
    status_code = status.HTTP_409_CONFLICT

class HotelNotFoundException(BookingException):
    detail = "Hotel not found"
    status_code = status.HTTP_409_CONFLICT

class RoomNotFoundException(BookingException):
    detail = "Room not found"
    status_code = status.HTTP_409_CONFLICT

class BookingNotFoundException(BookingException):
    detail = "Booking not found"
    status_code = status.HTTP_409_CONFLICT