from dataclasses import dataclass


@dataclass
class FloorMap:
    map_name: str
    map_matrix: list[list[int]]
