class DomainError(Exception):
    """Base class for every business-rule violation in the app."""

    message = "Something went wrong"


class EmailAlreadyRegisteredError(DomainError):
    """Raised when someone registers with an email that already has an account."""

    message = "Email already registered"


class InvalidCredentialsError(DomainError):
    """Raised when the email or password given at login is wrong."""

    message = "Invalid email or password"
    
    
class NotAuthenticatedError(DomainError):
    """Raised when a protected route is called without a valid login token."""

    message = "Not authenticated"
    

class AdminRequiredError(DomainError):
    """Raised when a logged-in user without the admin role tries an admin action."""

    message = "Admin access required"
    
class EventCodeAlreadyExistsError(DomainError):
    """Raised when an event is saved with a code that another event already uses."""

    message = "Event code already exists"    
    
    
class EventNotFoundError(DomainError):
    """Raised when an event is asked for by an id that no event has."""

    message = "Event not found"    
    
    
    
class NotEnoughSeatsError(DomainError):
    """Raised when someone books more tickets than the event has seats left."""

    message = "Not enough seats available"    
    
    
    
class EventAlreadyStartedError(DomainError):
    """Raised when someone tries to book an event whose start time has passed."""

    message = "Event has already started"    
    
    
    
    
class BookingNotFoundError(DomainError):
    """Raised when a booking is not found for the user who asked for it."""

    message = "Booking not found"
    
    

class BookingAlreadyCancelledError(DomainError):
    """Raised when someone cancels a booking that is already cancelled."""

    message = "Booking is already cancelled"    
    
    
class EventHasBookingsError(DomainError):
    """Raised when an admin deletes an event that people have booked."""

    message = "Event has bookings and cannot be deleted"
    
    
    