"""
app.py
IS 467 - Introduction to Geographic Information Systems
Project: Emergency Services & Pharmacy Coverage Buffer System

This is the Flask backend. It has only two jobs:
  1. Serve the map page (templates/index.html).
  2. Read the facilities from SQL Server and give them to the page as JSON.

How the pieces fit together:
    SQL Server (GIS_Emergency_DB)  --pyodbc-->  Flask (/api/facilities)  --fetch-->  Leaflet map
"""

import pyodbc
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)


# ============================================================
# 1) DATABASE CONFIGURATION  <-- EDIT THIS PART ONLY
# ============================================================
# If you use Windows Authentication in SSMS (the default when you
# connect with your Windows account), keep USE_WINDOWS_AUTH = True.
# If you created a SQL Server login (e.g. "sa"), set it to False and
# fill in SQL_USERNAME / SQL_PASSWORD below.
USE_WINDOWS_AUTH = True

# The instance name you see in SSMS's "Connect to Server" window.
# Examples: r"localhost\SQLEXPRESS", r"DESKTOP-ABC\SQLEXPRESS", "localhost"
SQL_SERVER = r"localhost\SQLEXPRESS"

DATABASE_NAME = "GIS_Emergency_DB"

# Only used when USE_WINDOWS_AUTH = False
SQL_USERNAME = "sa"
SQL_PASSWORD = "YourStrongPassword123"

# ODBC driver installed on your PC. Check "ODBC Data Sources (64-bit)"
# in Windows if the app cannot find it. Common values:
#   "ODBC Driver 18 for SQL Server"
#   "ODBC Driver 17 for SQL Server"
ODBC_DRIVER = "ODBC Driver 17 for SQL Server"


def build_connection_string():
    """
    Build the pyodbc connection string from the settings above.

    We build it by joining small strings instead of writing one giant
    line, because it is easier to see what each part means.
    """
    # The driver name must be wrapped in { } braces in a connection string
    connection_string = (
        "DRIVER={" + ODBC_DRIVER + "};"
        "SERVER=" + SQL_SERVER + ";"
        "DATABASE=" + DATABASE_NAME + ";"
    )

    if USE_WINDOWS_AUTH:
        # Trusted_Connection=yes means "log in with my Windows account"
        connection_string += "Trusted_Connection=yes;"
    else:
        # Classic SQL Server username / password login
        connection_string += "UID=" + SQL_USERNAME + ";PWD=" + SQL_PASSWORD + ";"

    # Newer ODBC drivers encrypt the connection by default. Local SQL Server
    # installs use a self-signed certificate, so we tell the driver to trust it.
    connection_string += "TrustServerCertificate=yes;"

    return connection_string


def get_db_connection():
    """
    Open and return a new connection to SQL Server.

    timeout=5 means: if the server is not reachable, give up after
    5 seconds instead of leaving the web page spinning forever.
    """
    return pyodbc.connect(build_connection_string(), timeout=5)


# ============================================================
# 2) ROUTES
# ============================================================
@app.route("/")
def home():
    """Show the dashboard page."""
    return render_template("index.html")


@app.route("/api/facilities")
def get_facilities():
    """
    Return every facility as a JSON array, for example:

    [
      {"id": 1, "name": "Kasr Al-Ainy Hospital", "category": "Hospital",
       "phone": "+20 2 2364 1000", "latitude": 30.0301,
       "longitude": 31.2296, "buffer_radius_meters": 2500},
      ...
    ]

    The frontend uses these numbers to place markers and draw buffer circles.
    """
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id,
                   name,
                   category,
                   phone,
                   latitude,
                   longitude,
                   buffer_radius_meters
            FROM dbo.EmergencyFacilities
            ORDER BY id;
            """
        )

        rows = cursor.fetchall()

        # cursor.description holds the column names of the SELECT above,
        # e.g. [('id', ...), ('name', ...), ...]. We take just the names
        # so we can turn each database row into a friendly dictionary.
        column_names = [column[0] for column in cursor.description]
        facilities = [dict(zip(column_names, row)) for row in rows]

        return jsonify(facilities)

    except pyodbc.Error as db_error:
        # Something is wrong with SQL Server / the connection string.
        # We print the technical details to the VS Code terminal for us,
        # and send a short, readable message to the browser.
        print("Database error:", db_error)
        return jsonify({"error": "Could not load facilities from the database."}), 500

    finally:
        # Always free the connection, even if an error happened above.
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


@app.route("/api/nearest")
def get_nearest():
    """
    The "smart assistant" route: I give it my coordinates and what I need,
    and it answers with the closest matching facility.

    Example:
        /api/nearest?lat=30.0444&lon=31.2357&category=Hospital

    category is optional. Leave it out (or send it empty) to search both
    hospitals and pharmacies.

    The distance is calculated inside SQL Server with the Haversine
    formula, which gives the great-circle distance between two points on
    the Earth. That is why the SQL below has trigonometry in it: the
    formula needs the degrees converted to radians first.
    """
    # ---------- 1) Read and check what the page sent us ----------
    lat_text = request.args.get("lat", "")
    lon_text = request.args.get("lon", "")
    category = request.args.get("category", "").strip()

    try:
        lat = float(lat_text)
        lon = float(lon_text)
    except ValueError:
        return jsonify({
            "error": "lat and lon must be numbers, e.g. ?lat=30.0444&lon=31.2357"
        }), 400

    # Reject values that could not be a real place on Earth
    if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
        return jsonify({
            "error": "lat must be between -90 and 90, lon between -180 and 180."
        }), 400

    if category not in ("", "Hospital", "Pharmacy"):
        return jsonify({
            "error": "category must be Hospital, Pharmacy, or empty for both."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Haversine distance in meters between (lat, lon) and each facility.
        # 6371000.0 is the radius of the Earth in meters.
        distance_sql = """
            2 * 6371000.0 * ASIN(SQRT(
                POWER(SIN(RADIANS(latitude - ?) / 2.0), 2) +
                COS(RADIANS(?)) * COS(RADIANS(latitude)) *
                POWER(SIN(RADIANS(longitude - ?) / 2.0), 2)
            ))
        """

        # TOP 1 + ORDER BY distance gives us only the closest facility
        query = (
            "SELECT TOP 1 id, name, category, phone, latitude, longitude, "
            "buffer_radius_meters, " + distance_sql + " AS distance_meters "
            "FROM dbo.EmergencyFacilities "
        )

        # The three ? in distance_sql are: my latitude, my latitude, my longitude
        parameters = [lat, lat, lon]

        if category:
            query += "WHERE category = ? "
            parameters.append(category)

        query += "ORDER BY distance_meters ASC;"

        cursor.execute(query, parameters)
        row = cursor.fetchone()

        if row is None:
            return jsonify({"error": "No facility found for that category."}), 404

        column_names = [column[0] for column in cursor.description]
        nearest = dict(zip(column_names, row))

        # A whole number of meters is easier to read than 588.1234...
        nearest["distance_meters"] = int(round(nearest["distance_meters"]))

        return jsonify(nearest)

    except pyodbc.Error as db_error:
        print("Database error:", db_error)
        return jsonify({"error": "Could not search the database."}), 500

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


# ============================================================
# 3) START THE DEVELOPMENT SERVER
# ============================================================
if __name__ == "__main__":
    # debug=True reloads the page automatically when you save a file.
    # Turn it off before showing the project on a public network.
    app.run(debug=True, host="127.0.0.1", port=5000)
