# E Map — Emergency Services & Pharmacy Coverage Buffer System

Web GIS project for **IS.467 – Introduction to Geographic Information Systems**.

It shows every hospital and pharmacy in Egypt on an interactive map, finds the
nearest facility from any start point, and draws the driving route to it.

## Stack

| Part | Used |
| --- | --- |
| Backend | Python 3 + Flask |
| Database | Microsoft SQL Server 2022 (pyodbc) |
| Frontend | HTML5, CSS3, vanilla JavaScript, Leaflet.js |
| Data | 1,244 facilities (685 hospitals + 559 pharmacies) |

## Features

- All 1,244 facilities as red (hospital) and blue (pharmacy) pins.
- "Show on the map" chips: All / Hospitals / Pharmacies. The filter also
  limits the nearest-facility search.
- Search by governorate → district / city → street → building number, with
  live suggestions, or type coordinates directly (`30.0610, 31.2200`).
- "Pick start point": click the map to drop a draggable green dot, then get the
  nearest facility and the real driving track from that point.
- Click any pin to route to it from the start point.
- "Use my location" with the browser Geolocation API.
- Hospitals of Cairo, Giza and 6th of October come from real OpenStreetMap data.

## Run it locally

1. Open `database.sql` in SQL Server Management Studio and press **F5**.
   It creates `GIS_Emergency_DB` and inserts all 1,244 rows.
2. Install the Python packages:

   ```
   pip install -r requirements.txt
   ```

3. Edit the database settings at the top of `app.py`
   (`SQL_SERVER`, `ODBC_DRIVER`, and `USE_WINDOWS_AUTH` if you use a SQL login).
4. Start the app:

   ```
   python app.py
   ```

5. Open http://127.0.0.1:5000 in the browser.

On Windows you can also double-click `start_map.bat`.

## API

| Route | What it returns |
| --- | --- |
| `GET /` | The map page |
| `GET /api/facilities` | Every facility as JSON |
| `GET /api/nearest?lat=..&lon=..&category=Hospital` | The closest facility, with Haversine distance in meters |

## Folder layout

```
app.py                     Flask backend and the two API routes
database.sql               creates the database, table and 1,244 rows
templates/index.html       the map page (Leaflet + fetch + search logic)
static/style.css           styling for the header, panel and map
start_map.bat              Windows launcher
docs/                      backend documentation page
screenshots/               figures used in the report
build_report.py            builds the Word report
fetch_osm_hospitals.py     downloads real hospitals from Overpass (OSM)
migrate_data.py            migration script that inserted the OSM hospitals
README.txt                 step-by-step setup guide
```
