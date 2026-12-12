class EmailAlreadyRegisteredError(Exception):
    """Raised when someone registers with an email that already has an account."""