import csv
import datetime
from pathlib import Path
from typing import Sequence

from src.models.cleaning_session import CleaningSession


def generate_csv_from_cleaning_sessions(
    cleaning_sessions: Sequence[CleaningSession],
    dirpath: Path = Path("../history/"),
):
    """
    Receive a list of cleaning sessions and generate a csv file.

    Parameters
    ----------
    cleaning_sessions: Sequence[CleaningSession]
        List of cleaning_sessions to save in a csv file.
    dirpath: Path
        Location where the csv file will be saved.

    Returns
    -------
    filepath: str
        Path to the csv file.

    filename: str
        Name of the generated csv file.
    """

    # Create path if it does not exist
    dirpath.mkdir(parents=True, exist_ok=True)

    # Generate filepath
    date_str = datetime.datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    filename = f"cleaning_history_{date_str}.csv"
    filepath = dirpath / filename

    with open(filepath, "w+") as csvfile:
        writer = csv.writer(csvfile)
        if cleaning_sessions and len(cleaning_sessions) > 0:
            writer.writerow(cleaning_sessions[0].get_column_names())
        for cleaning_session in cleaning_sessions:
            writer.writerow(cleaning_session.get_values())

    return filepath, filename
