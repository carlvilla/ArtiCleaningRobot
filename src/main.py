import logging
import os
import shutil
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

import uvicorn
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Request, UploadFile
from fastapi.responses import JSONResponse
from sqlmodel import Session, select
from starlette.responses import FileResponse

from src.db.db import get_session
from src.models.cleaning_order import CleaningOrder
from src.models.cleaning_robots import robot_factory
from src.models.cleaning_session import CleaningSession
from src.utils.exceptions.custom_exceptions import (
    CustomException,
    NoMapProvidedException,
)
from src.utils.io.csv_files import generate_csv_from_cleaning_sessions
from src.utils.map_parsers.map_parser import load_map

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | "
    "%(module)s:%(funcName)s:%(lineno)d - %(message)s",
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Instantiate the default robot and map
    robot_type = os.getenv("DEFAULT_ROBOT", "basic")
    app.state.cleaning_robot = robot_factory.create_robot(robot_type)
    app.state.map_to_clean = None
    # default_map_to_clean_str = os.getenv("DEFAULT_MAP", None)
    # assert default_map_to_clean_str
    # default_map_to_clean = Path(default_map_to_clean_str)
    # app.state.map_to_clean = load_map(default_map_to_clean)
    yield
    logger.info("Articleaning robot going to sleep...")


app = FastAPI(lifespan=lifespan)


@app.post("/clean")
def clean(
    cleaning_order: CleaningOrder, session: Session = Depends(get_session)
) -> JSONResponse:
    if not app.state.map_to_clean:
        raise NoMapProvidedException("Tried to clean without providing a map")

    # Retrieve necessary variables
    map_to_clean = app.state.map_to_clean
    cleaning_robot = app.state.cleaning_robot

    # Starting cleaning session
    logger.info(
        "Starting cleaning routine using a %s, from the coordinates (%s, %s)",
        cleaning_robot,
        cleaning_order.x,
        cleaning_order.y,
    )
    cleaning_session = cleaning_robot.clean(
        cleaning_order=cleaning_order, map_to_clean=map_to_clean
    )

    # Store cleaning sessionin the database
    session.add(cleaning_session)
    session.commit()

    return JSONResponse(content=cleaning_session.to_json())


@app.post("/set-map")
def set_map(file: UploadFile = File(...)) -> JSONResponse:
    assert file.filename, "No file provided"
    file_extension = "." + file.filename.split(".")[-1].lower()

    # Create a temp file, so the same logic is used to read uploaded and
    # and saved files
    with NamedTemporaryFile(
        delete=True, suffix=file_extension, prefix=file.filename
    ) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp.flush()
        tmp_path = Path(tmp.name)
        app.state.map_to_clean = load_map(tmp_path)
    logger.debug("Provided map is: %s", app.state.map_to_clean)

    return JSONResponse(content={"message": "Map set sucessfully!"})


@app.get("/history")
def get_history(session: Session = Depends(get_session)):
    # Retrieve all cleaning sessions from the database
    statement = select(CleaningSession)
    cleaning_sessions = session.exec(statement).all()
    # Generate a CSV file from the retrieved cleaning sessions
    dirpath, filepath = generate_csv_from_cleaning_sessions(cleaning_sessions)
    # Return CSV file
    return FileResponse(
        dirpath, media_type="application/octet-stream", filename=filepath
    )


@app.exception_handler(CustomException)
async def exception_custom_handler(
    request: Request, exec: CustomException
) -> JSONResponse:
    logger.error("Error occured: %s", exec.message)
    return JSONResponse(
        status_code=exec.status_code,
        content={"message": exec.message},
    )


@app.exception_handler(Exception)
async def exception_all_handler(request: Request, exec: Exception) -> JSONResponse:
    logger.error("Error occured: %s", str(exec))
    return JSONResponse(
        status_code=500,
        content={"message": str(exec)},
    )


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
