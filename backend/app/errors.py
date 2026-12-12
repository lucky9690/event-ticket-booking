class DomainError(Exception):
    """Base class for every business-rule violation in the app."""

    message = "Something went wrong"


class EmailAlreadyRegisteredError(DomainError):
    """Raised when someone registers with an email that already has an account."""

    message = "Email already registered"