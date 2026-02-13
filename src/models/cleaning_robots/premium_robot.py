import logging
from typing import override

from src.models.cleaning_robots.base_robot import BaseRobot

logger = logging.getLogger(__name__)


class PremiumRobot(BaseRobot):
    @override
    def _detect_if_tile_is_clean(
        self, name_map_to_clean, x_coordinate: int, y_coordinate: int
    ) -> bool:
        # The premium robot can detect if a tile is clean.
        is_cleaned = False
        if x_coordinate < len(
            self.cleaned_tiles_matrices[name_map_to_clean]
        ) and y_coordinate < len(self.cleaned_tiles_matrices[name_map_to_clean][0]):
            is_cleaned = self.cleaned_tiles_matrices[name_map_to_clean][x_coordinate][
                y_coordinate
            ]
        return is_cleaned

    def __str__(self) -> str:
        return "Premium ArtiCleaning Robot"
