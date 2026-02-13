# ArtiCleaningRobot
Streamlit restful app for remotely control ArtiCleaning robots and store cleaning session reports in a local database. This is a simple project for educational purposes.

## Installation
This project requires Python 3.14 and the dependencies listed in `pyproject.toml`. It is recommended to use [uv](https://docs.astral.sh/uv/getting-started/installation/) package manager for a simpler installation of the virtual environment and dependencies as follows:
```console
uv sync
```

## Environmental varibles
The app uses the following environmental variables, which can be set in a `.env` file in the root of the project:
- `DATABASE_URL`: the URL of the database to store the cleaning session reports, e.g., "sqlite:///data/sql_app.db"
- `REST_API_URL`: the URL of the REST API, e.g., "http://localhost:8000".
- `DEFAULT_ROBOT`: type of robot used, either `basic` or `premium`. This is currently the only way of changing the robot that is used. The premium robot does not count already cleaned tiles.

## Usage
The app consists of a FastAPI backend and a simple Streamlit frontend. Both processes **must be deployed from the root directory** of the project.

The backend can be deployed as follows (listening at `http://localhost:8000`):
```console
uvicorn src.main:app
```

The frontend can be deployed as follows (listening at `http://localhost:8501`):
```console
streamlit run src/app.py
```

They can be also deployed with uv as follows:
```console
uv run uvicorn src.main:app
uv run streamlit run src/app.py
```


The following image shows the UI of the app, which allows to test the endpoints and visualize the cleaning session reports stored in the database. The steps to perform a cleaning session are:
1. Upload a map in either JSON or TXT format.
2. Click the `Set map to clean` button to set the map in the backend.
3. Provide the initial coordinates and the sequence of actions to perform the cleaning session.
4. Click the `Start cleaning session` button to start the cleaning session and visualize the generated report.
5. Click the `Download cleaning history` button to visualize the cleaning session reports stored in the database.

![image](imgs/gui.png)


## Folder structure
The app has the following folder structure:
- `src/`: contains the source code of the app.
- `data/`: contains the database file.
- `map_samples/`: contains sample maps in both JSON and TXT formats.
- `history/`: contains requested cleaning sessions through the endpoint `/history`.
- `imgs/`: contains images used in the README file.


## Map formats

Currently, the app supports two map formats: JSON and TXT. Note that this app considers **the origin of the map to be in the top left corner**, with the x-axis pointing downwards and the y-axis pointing rightwards.

Example TXT map:
```
xxxxxoooooxxxxx
ooooooooooooooo
ooooooooooooooo
ooooooooooooooo
oooooxxxxxooooo
````

Example JSON map:
```json
{
    "rows": 10,
    "cols": 10,
    "tiles": [
        {
            "x": 0,
            "y": 0,
            "walkable": false
        },
        {
            "x": 0,
            "y": 1,
            "walkable": false
        },
        {
            "x": 2,
            "y": 4,
            "walkable": false
        },
        {
            "x": 2,
            "y": 5,
            "walkable": false
        }
    ]
}
```

Note that the JSON maps expects a list of tiles, each a dictionary with the position of the tile and a walkable flag. Only non-walkable tiles would be considered, as other tiles will be considered walkable by default.




## Endpoints

The following endpoints are currently implemented. This readme provides examples of cURL HTPP requests to test the endpoints, although the UI can also be used.

### /set-map

The maps are transformed into a 2D list of integers, where 0 indicates a walkable tile and 1 indicates a non-walkable tile. The map is stored in memory and will be used for the cleaning process when the /clean endpoint is called. An int matrix is used in case future extensions could consider different types of tiles.

Example (execute from the root of the project):
```console
curl -X 'POST' \
  'http://localhost:8000/set-map' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'file=@map_samples/larger_map.txt;type=text/plain'
```

### /clean

The robot will start cleaning the provided map, including the initial provided coordinates (if the are valid) and the following tiles defined by the cleaning sequence of actions. An error will be raised if no map is previously set with the `/set-map` endpoint.

The following examples show some sucessfull and erroneous cleaning sessions.

Example of a successful cleaning session in map `map_samples/map.txt`:
```console
curl -X 'POST' \
  'http://localhost:8000/clean' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "x": 1,
  "y": 0,
  "actions": [
    "east:3", "south:2", "east:2"
  ]
}'
```

Example of a sequence of actions that would lead to an obstacle in map `map_samples/map.txt`, but to a successful cleaning session in the larger map `map_samples/larger_map.txt`:
```console
curl -X 'POST' \
  'http://localhost:8000/clean' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "x": 1,
  "y": 0,
  "actions": [
    "east:3", "south:2", "east:2", "west:2", "north:2", "south:3", "east:4"
  ]
}'
```

Example of an erroneous cleaning due to invalid intial coordinates in map `map_samples/map.txt`:
```console
curl -X 'POST' \
  'http://localhost:8000/clean' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "x": 5,
  "y": 4,
  "actions": [
    "east:3", "south:1"
  ]
}'
```

The generated report after the cleaning contains the following information:
- `cleaned_tiles`: the tiles that were cleaned during the session, including the starting tile.
- `session_final_state`: the final state of the cleaning session, either `completed` or `error`.
- `session_final_state_description`: a description of the final state of the cleaning session, which can be useful in case of an error.

Cleaning session reports are stored in a local database. The relational database only contains one Table with the following information:
- `session_start_time` (primary key): starting date of the cleaning session.
- `map_name` (primary key): name of the map file defining the floor to clean. This is necessary to retrieve previously cleaned tiles for the premium robot.
- `session_final_state`: final state of the cleaning session.
- `num_actions`: number of actions performed by the robot during the cleaning session, independetly of the number of cleaned tiles.
- `num_cleaned_tiles`: number of tiles cleaned, including the initial tile.
- `duration`: duration of the cleaning session.

### /history

Example:
```console
curl -X 'GET' \
  'http://localhost:8000/history' \
  -H 'accept: application/json'
```

## Testing
The app includes some basic tests for the endpoints, which can be found in the `test/`. The following command can be used to run the tests:
```console
uv run pytest
```
