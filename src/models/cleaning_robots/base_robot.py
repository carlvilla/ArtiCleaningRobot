import datetime
import logging
import time
from abc import ABC

from src.db import db
from src.models.cleaning_order import CleaningOrder
from src.models.cleaning_session import CleaningSession
from src.models.map import FloorMap
from src.utils.coordinates.coordinates_utils import is_coordinate_valid
from src.utils.exceptions.custom_exceptions import (
    NonValidCoordinatesException,
    TileNotCleanedException,
)

logger = logging.getLogger(__name__)


class BaseRobot(ABC):
    """
    Class representing a basic cleaning robot. It implements common logic share by other robot models.
    """

    def __init__(self):
        # Matrix of already cleaned tiles for each map. Only certain robots can detect the cleaned tiles. If the application is restarted, the tiles are assumed to be dirty again
        self.cleaned_tiles_matrices = {}

    def clean(
        self, cleaning_order: CleaningOrder, map_to_clean: FloorMap
    ) -> CleaningSession:
        """
        The robot start cleaning a provided map given a cleaning order.

        Parameters
        ----------
        cleaning_order: CleaningOrder
            The cleaning order containing the initial coordinates and the cleaning sequence of actions.
        map_to_clean: FloorMap
            The map to clean.

        Returns
        -------
        CleaningSession
            CleaningSession object with the results of the cleaning process.

        """
        # Record UTC datetime in iso format
        start_datetime = datetime.datetime.now(datetime.timezone.utc).isoformat()

        # Retrieve matrix and name of map to clean
        name_map_to_clean = map_to_clean.map_name
        matrix_map_to_clean = map_to_clean.map_matrix

        # Retrieve matrix of already cleaned tiles
        matrix_cleaned_tiles = self._initialize_cleaned_tiles_matrix(
            name_map_to_clean, matrix_map_to_clean
        )

        # Initialize result variables
        cleaned_tiles = []
        num_actions = 0
        start_time = time.time()

        try:
            # Clean the first coordinate, if possible.
            x_coordinate_to_clean_next = cleaning_order.x
            y_coordinate_to_clean_next = cleaning_order.y

            # Only clean the tile if it was not cleaned before
            was_tile_cleaned = self._clean_tile(
                x_coordinate_to_clean_next,
                y_coordinate_to_clean_next,
                matrix_map_to_clean,
                is_tile_clean=self._detect_if_tile_is_clean(
                    name_map_to_clean,
                    x_coordinate_to_clean_next,
                    y_coordinate_to_clean_next,
                ),
            )
            if was_tile_cleaned:
                cleaned_tiles.append(
                    (x_coordinate_to_clean_next, y_coordinate_to_clean_next)
                )
                self.cleaned_tiles_matrices[name_map_to_clean][
                    x_coordinate_to_clean_next
                ][y_coordinate_to_clean_next] = True

            for action in cleaning_order.actions:
                (
                    x_coordinate_to_clean_next,
                    y_coordinate_to_clean_next,
                ) = self._apply_action(
                    action, x_coordinate_to_clean_next, y_coordinate_to_clean_next
                )

                # Clean the following tile
                was_tile_cleaned = self._clean_tile(
                    x_coordinate_to_clean_next,
                    y_coordinate_to_clean_next,
                    map_to_clean.map_matrix,
                    is_tile_clean=self._detect_if_tile_is_clean(
                        name_map_to_clean,
                        x_coordinate_to_clean_next,
                        y_coordinate_to_clean_next,
                    ),
                )

                if was_tile_cleaned:
                    cleaned_tiles.append(
                        (x_coordinate_to_clean_next, y_coordinate_to_clean_next)
                    )
                    self.cleaned_tiles_matrices[name_map_to_clean][
                        x_coordinate_to_clean_next
                    ][y_coordinate_to_clean_next] = True
                num_actions += 1

            # Store the currently cleaned tiles in the robot memory
            self.cleaned_tiles_matrices[map_to_clean.map_name] = matrix_cleaned_tiles

            # If not exception was raised, the cleaning process was a sucess
            session_final_state = "completed"
            session_final_state_description = f"The {self} cleaned the map successfully"
        except (TileNotCleanedException, NonValidCoordinatesException) as e:
            session_final_state = "error"
            session_final_state_description = e.message

        # Compute cleaning duration
        duration = time.time() - start_time

        # Create cleaning session object
        cleaning_session = CleaningSession(
            session_start_time=start_datetime,
            map_name=map_to_clean.map_name,
            session_final_state=session_final_state,
            num_actions=num_actions,
            num_cleaned_tiles=len(cleaned_tiles),
            duration=duration,
        )
        # Save final state description and cleaned tiles and state description without storing them in the database
        cleaning_session._session_final_state_description = (
            session_final_state_description
        )
        cleaning_session._cleaned_tiles = cleaned_tiles
        db.save_cleaning_session(cleaning_session)

        return cleaning_session

    def _initialize_cleaned_tiles_matrix(
        self, name_map_to_clean: str, matrix_map_to_clean: list[list[int]]
    ) -> list[list[bool]]:
        """
        Initialize the matrix of cleaned tile for the given floor map if necessary.

        Parameters
        ----------
        name_map_to_clean: str
            Name of the map to clean, used to retrieve the corresponding cleaned tiles matrix.
        matrix_map_to_clean: list[list[int]]
            Matrix representing the map to clean, used to initialize the cleaned tiles matrix with the same dimensions.

        Returns
        -------
        list[list[bool]]
            Matrix of cleaned tiles for the map to clean, where True represents a cleaned tile.
        """
        if name_map_to_clean not in self.cleaned_tiles_matrices:
            self.cleaned_tiles_matrices[name_map_to_clean] = [
                [False] * len(matrix_map_to_clean[0])
                for _ in range(len(matrix_map_to_clean))
            ]
        return self.cleaned_tiles_matrices[name_map_to_clean]

    def _clean_tile(
        self, x: int, y: int, map_to_clean: list[list[int]], is_tile_clean: bool = False
    ) -> bool:
        """
        Tries to clean a tile given its coordenates. If an obstacle is detected, an exception is raised, so the cleaning process should be expected to stop.

        Parameters
        ----------
        x: int
            x-coordinate of the tile to clean.
        y: int
            y-coordinate of the tile to clean.
        map_to_clean: list[list[int]]
            Matrix representing the map to clean.
        is_tile_clean: bool
            Flag indicating if the tile was already cleaned in a previous cleaning session.

        Returns
        -------
        bool
            True if the tile was cleaned during this cleaning session, False otherwise.

        """
        is_coordinate_valid(x, y, map_to_clean)

        # Check if there is any obstacle
        if map_to_clean[x][y] == 1:
            raise TileNotCleanedException(
                f"An obstacle was detected in tile ({x}, {y}), so the cleaning process was stopped",
                x,
                y,
            )

        # If the tile is already cleaned, we skip the cleaning process.
        if is_tile_clean:
            logger.info("Tile (%s, %s) is already cleaned. Skipping", x, y)
            return False

        logger.info("Tile (%s, %s) cleaned successfully", x, y)

        return True

    def _apply_action(self, action: str, x: int, y: int) -> tuple[int, int]:
        """
        Apply an action to a given coordinate.

        Parameters
        ----------
        action: str
            Action to apply, currently supported "east", "west", "south" and "north"
        x: int
            x-coordinate value
        y: int
            y-coordinate value

        Returns
        -------
        int
            x-coordinate value after applying the action
        int
            y-coordinate value after applying the action

        """
        if action == "north":
            return x - 1, y
        elif action == "south":
            return x + 1, y
        elif action == "west":
            return x, y - 1
        elif action == "east":
            return x, y + 1
        else:
            raise NotImplementedError(
                f"The action {action} is currently not implemented"
            )

    def _detect_if_tile_is_clean(
        self,
        name_map_to_clean: str,
        x_coordinate: int,
        y_coordinate: int,
    ) -> bool:
        """
        Detect if a tile is clean by checking the robot memory of cleaned tiles for the map to clean. A base robot cannot detect if a tile is clean, so this method will return False, but it can be override by other models that could detect clean tiles.

        Parameters
        ----------
        name_map_to_clean : str
            Name of the map to clean, used to retrieve the corresponding cleaned tiles matrix from the robot memory.
        x_coordinate : int
            X coordinate of the tile to check.
        y_coordinate : int
            Y coordinate of the tile to check.

        Returns
        -------
        bool
            True if the tile is clean, False otherwise.
        """
        # The basic robot cannot detect if a tile is clean.
        return False

    def __str__(self) -> str:
        return "Basic ArtiCleaning Robot"
