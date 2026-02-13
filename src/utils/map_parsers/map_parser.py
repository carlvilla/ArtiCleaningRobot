import json
import logging
from pathlib import Path
from typing import Any

from src.models.map import FloorMap
from src.utils.coordinates.coordinates_utils import is_coordinate_valid
from src.utils.exceptions.custom_exceptions import (
    MapFormatException,
    NonValidCoordinatesException,
)

logger = logging.getLogger(__name__)


def load_map(filepath: Path) -> FloorMap:
    logger.info("Setting the following map to clean: (%s)", filepath)
    file_format = filepath.suffix

    if file_format == ".txt":
        map_matrix = _load_txt_map(filepath)
    elif file_format == ".json":
        map_matrix = _load_json_map(filepath)
    else:
        raise NotImplementedError(
            f"Maps in format {file_format} are currently not supported"
        )

    # Create map object with filename and matrix
    floor_map = FloorMap(map_name=filepath.name, map_matrix=map_matrix)
    return floor_map


def _load_json_map(filepath: Path) -> list[list[int]]:
    """
    Load a map from a JSON file. The expected format of the JSON file is:
    {
        "rows": int,
        "cols": int,
        "tiles": list[{"x": int, "y": int, "walkable": bool}]
    }
    Parameters
    ----------
    filepath : Path
        The path to the JSON file containing the map.
    Returns
    -------
    list[list[int]]
        A 2D list representing the map, where 0 indicates a walkable tile and 1 indicates a non-walkable tile.
    """
    logger.info("Loading map from %s in JSON format", filepath)

    with open(filepath) as map_file:
        map_json = json.load(map_file)

        # Check that the json file has the expected entries
        for entry in ["rows", "cols"]:
            if entry not in map_json:
                raise MapFormatException(f"Json files should include a {entry} entry")

        # Initialize map matrix
        rows = map_json["rows"]
        cols = map_json["cols"]
        map_matrix = initialize_map_matrix(rows, cols)

        # Define non walkable tiles if tiles entry was included
        if "tiles" in map_json:
            tiles_dicts = map_json["tiles"]
            for tile_dict in tiles_dicts:
                x, y, is_walkable = _is_json_tile_valid(tile_dict, map_matrix)
                if not is_walkable:
                    map_matrix[x][y] = 1

    return map_matrix


def _is_json_tile_valid(
    tile_dict: dict[str, Any], map_matrix: list[list[int]]
) -> tuple[int, int, bool]:
    """
    Check if a given tile in a JSON file is valid for the specified map. If it is, the coordinates and walkable flag are returned.
    """

    # Check expected entries are present
    for entry in ["x", "y", "walkable"]:
        if "x" not in tile_dict:
            raise MapFormatException(
                f"All tiles especified in a JSON file must have a '{entry}' entry"
            )

    # Retrieve coordinates and check if they are correct
    x = tile_dict["x"]
    y = tile_dict["y"]
    is_coordinate_valid(x, y, map_matrix)

    # Check if walkable flag is a boolean
    is_walkable = tile_dict["walkable"]
    if not isinstance(is_walkable, bool):
        raise NonValidCoordinatesException(
            "Walkable flag in JSON files must be a boolean (true or false)"
        )

    return x, y, is_walkable


def _load_txt_map(filepath: Path) -> list[list[int]]:
    logger.info("Loading map from %s in TXT format", filepath)

    # Create empty matrix
    map_matrix: list[list[int]] = []

    # TODO: check that only x and o are speficied
    # TODO: use common method to initialize matrix
    with open(filepath) as map_file:
        # map_content = map_file.read()
        rows = map_file.readlines()
        if len(rows) == 0:
            raise MapFormatException("The provided TXT file is empty")
        # Iterate over rows and characters
        for row in rows:
            matrix_row = []
            for c in row.strip():
                if c not in ["o", "x"]:
                    raise MapFormatException(
                        f"Invalid character '{c}' found in TXT map file. Only 'o' and 'x' are allowed."
                    )
                matrix_row.append(0 if c == "o" else 1)
            map_matrix.append(matrix_row)

    return map_matrix


def initialize_map_matrix(rows: int, cols: int):
    """
    Method used to initialize a map matrix. It will be a list of lists containing integers (0: walkable, 1:non-walkable),
    in case future extensions could consider other possible obstacles.
    """
    map_matrix = [[0] * cols for _ in range(rows)]
    return map_matrix
