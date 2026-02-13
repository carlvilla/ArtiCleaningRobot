from typing import Any, Optional

from pydantic import PrivateAttr
from sqlmodel import Field, SQLModel


class CleaningSession(SQLModel, table=True):
    """
    Class representing a cleaning session. It is used to store the cleaning sessions in a local database.
    """

    # It is assumed that two cleaning sessions will not be launched and stored at the same time in the db
    session_start_time: str = Field(primary_key=True)
    map_name: str = Field(primary_key=True)
    session_final_state: str
    num_actions: int
    num_cleaned_tiles: int
    duration: float

    _cleaned_tiles: list[tuple[int, int]] = PrivateAttr(default_factory=list)
    _session_final_state_description: Optional[str] = PrivateAttr(default=None)

    def get_column_names(self) -> list[str]:
        return [
            "session_start_time",
            "map_name",
            "session_final_state",
            "num_actions",
            "num_cleaned_tiles",
            "duration",
        ]

    def get_values(self) -> list[Any]:
        return [
            self.session_start_time,
            self.map_name,
            self.session_final_state,
            self.num_actions,
            self.num_cleaned_tiles,
            self.duration,
        ]

    def to_json(self) -> dict[str, Any]:
        """
        Generate JSON report from cleaning session. For now, only the cleaned tiles, final state and description of the state are relevant.
        """
        return {
            "cleaned_tiles": self._cleaned_tiles,
            "session_final_state": self.session_final_state,
            "session_final_state_description": self._session_final_state_description,
        }
