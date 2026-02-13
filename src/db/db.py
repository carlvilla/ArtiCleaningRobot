import logging
import os
from typing import Optional, Sequence

from dotenv import load_dotenv
from sqlmodel import Session, SQLModel, create_engine, select

from src.models.cleaning_session import CleaningSession

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()
database_url = os.getenv("DATABASE_URL", None)
assert database_url
logger.info("Deploying SQL database from %s", database_url)

# Create engine to connect with the database speicfied in the environmental variables
engine = create_engine(database_url)
SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


def save_cleaning_session(cleaning_session: CleaningSession) -> None:
    """
    Insert cleaning session into the database.
    """
    with Session(engine) as session:
        session.add(cleaning_session)
        session.commit()


def get_cleaning_history(
    map_name: Optional[str] = None,
) -> Sequence[CleaningSession]:
    """
    Retrive all cleaning sessions from the database.

    Parameters
    ----------
    map_filename: str, Optional
        Filename of a map. If provided, only the cleaning sessions for that map are retrieved.

    Returns
    -------
    Sequence[CleaningSession]
        List of CleaningSession objects.

    """
    with Session(engine) as session:
        if map_name:
            statement = select(CleaningSession).where(
                CleaningSession.map_name == map_name
            )
        else:
            statement = select(CleaningSession)
        return session.exec(statement).all()
