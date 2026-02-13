"""
This module contains utility functions related to coordinates, such as validating that provided coordinates are valid and within the boundaries of a map."""

from src.utils.exceptions.custom_exceptions import NonValidCoordinatesException


def is_coordinate_valid(x: int, y: int, map_matrix: list[list[int]]) -> None:
    """
    Checks that the provided coordinates are valid, meaning that they are non-negative integers and that they are not
    outside the map boundaries. If any of these conditions is not met, an exception is raised.
    """
    if not isinstance(x, int) or x < 0 or not isinstance(x, int) or y < 0:
        raise NonValidCoordinatesException(
            "Coordinates of tiles must be non-negative integers"
        )

    # Check that the coordinates are not outside the map matrix
    num_rows = len(map_matrix)
    num_cols = len(map_matrix[0])
    if x >= num_rows or y >= num_cols:
        raise NonValidCoordinatesException(
            "Coordinates cannot be outside of the specified map boundaries."
        )
