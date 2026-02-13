import os
from io import StringIO

import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
REST_API_URL = os.getenv("REST_API_URL", None)
assert REST_API_URL, "URL of REST API not specified"

st.title("ArtiCLeaning - Robot Dashboard")


# ----------- utils
def process_error_message(data: dict) -> None:
    if "message" in data:
        st.error(f"{data['message']} (status code: {response.status_code})")
    elif "detail" in data:
        st.error(f"{data['detail'][0]['msg']} (status code: {response.status_code})")
    else:
        st.error("An unknown error occured")


# ----------- Set-map endpoint
uploaded_map_file = st.file_uploader(label="Set map to clean", type=["txt", "json"])
if st.button("Set map to clean"):
    if uploaded_map_file:
        response = requests.post(
            f"{REST_API_URL}/set-map",
            files={
                "file": (
                    uploaded_map_file.name,
                    uploaded_map_file,
                    uploaded_map_file.type,
                )
            },
            timeout=60,
        )
        if response.status_code == 200:
            st.success(f"Map {uploaded_map_file.name} set successfully!")
        else:
            data = response.json()
            process_error_message(data)
    else:
        st.error("No map was selected. Please, select a JSON or TXT map file first")


# ----------- Cleaning endpoint
x_coordinate = st.number_input(
    "Insert initial x-coordinate", min_value=0, key="x-coordinate"
)
y_coordinate = st.number_input(
    "Insert initial y-coordinate", min_value=0, key="y-coordinate"
)
actions_text = st.text_area(
    'Actions (comma-separated, e.g., north:2,east:1,south:3,west:5 or "north:2","east:1","south:3","west:5")',
    "east:3,south:2",
)

# Allow specifying the action with and without quotation (easier to copy from cURL requests)
actions = [
    action.strip().replace('"', "")
    for action in actions_text.split(",")
    if action.strip()
]

if st.button("Start cleaning session"):
    payload = {"x": x_coordinate, "y": y_coordinate, "actions": actions}
    response = requests.post(f"{REST_API_URL}/clean", json=payload, timeout=60)
    data = response.json()
    if response.status_code == 200:
        st.json(data)
    else:
        process_error_message(data)

# ----------- History endpoint

if st.button("Download history"):
    with st.spinner("Downloading cleaning session history...", show_time=True):
        response = requests.get(f"{REST_API_URL}/history", timeout=60)

    if response.status_code == 200:
        # Load CSV file as a pandas DF and display it
        csv_text = response.text
        df = pd.read_csv(StringIO(csv_text))
        st.dataframe(df)
    else:
        process_error_message(data)
