class CustomException(Exception):
    """Base custom exception"""

    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message: str = message
        self.status_code: int = status_code
        super().__init__(self.message)


class NonValidCoordinatesException(CustomException):
    """
    Exception raised if provided coordinates are erroneous.
    """

    def __init__(self, message) -> None:
        super().__init__(message, status_code=400)

    def __str__(self) -> str:
        return f"Provided tile coordinates are not valid: {self.message}"


class NoMapProvidedException(CustomException):
    """
    Exception raised if no map was provided.
    """

    def __init__(self, message) -> None:
        super().__init__(message, status_code=400)

    def __str__(self) -> str:
        return f"No map was provided: {self.message}"


class MapFormatException(CustomException):
    """
    Exception raised if the format of the provided maps are erroneous.
    """

    def __init__(self, message) -> None:
        super().__init__(message, status_code=400)

    def __str__(self) -> str:
        return f"The provided map could not be correctly parsed: {self.message}"


class TileNotCleanedException(CustomException):
    """
    Exception raised if a tile cannot be cleaned.
    """

    def __init__(self, message, x_coordinate, y_coordinate) -> None:
        super().__init__(message)
        self.x_coordinate = x_coordinate
        self.y_coordinate = y_coordinate

    def __str__(self) -> str:
        return f"The tile ({self.x_coordinate}, {self.y_coordinate}) cannot be clean because {self.message}"
