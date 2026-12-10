=====================================================================
EMERGENCY SERVICES & PHARMACY COVERAGE BUFFER SYSTEM
IS 467 - Introduction to Geographic Information Systems
=====================================================================

Project files
-------------
database.sql            -> creates the database, table and 1244 sample rows
app.py                  -> Flask backend (connects to SQL Server via pyodbc)
templates/index.html    -> the map page (Leaflet + fetch)
static/style.css        -> styling for header, floating panel and map
README.txt              -> this guide
start_map.bat           -> Windows launcher (double-click to open the map)

Project folder structure (keep it exactly like this):

    map project/
    |-- app.py
    |-- database.sql
    |-- README.txt
    |-- requirements.txt
    |-- templates/
    |   `-- index.html
    `-- static/
        `-- style.css

Flask looks for HTML inside "templates" and CSS/JS inside "static",
so those folder names must not be changed.


STEP 1 - Create the database in SSMS 2022
-----------------------------------------
1. Open SQL Server Management Studio 2022 and connect to your instance
   (for example: localhost\SQLEXPRESS, using Windows Authentication).
2. Click "New Query", then File > Open > File and choose database.sql
   (or just copy-paste the whole script into the query window).
3. Press Execute (F5). The Messages tab should say "Commands completed      successfully", and the last result grid should list all 1244 facilities.
4. Note the instance name at the top of the Object Explorer window
   (e.g. DESKTOP-1234\SQLEXPRESS) - you need it in Step 3.


STEP 2 - Install the Python dependencies
----------------------------------------
Open a terminal in VS Code (Terminal > New Terminal) and run:

    pip install flask pyodbc

If you prefer, you can install from the requirements file instead:

    pip install -r requirements.txt

You also need the "ODBC Driver 17 for SQL Server" (or 18) installed on
Windows. If the app says the driver cannot be found, install it from
Microsoft's download page, or change ODBC_DRIVER in app.py to the
driver name you do have. You can check installed drivers in Windows
under "ODBC Data Sources (64-bit)".


STEP 3 - Configure the connection string in app.py
-------------------------------------------------
Open app.py and edit the block under "1) DATABASE CONFIGURATION":

  a) SQL_SERVER  -> your instance name from Step 1.
                    Keep it a raw string: r"localhost\SQLEXPRESS"

  b) USE_WINDOWS_AUTH = True
     ...if you connect to SSMS with your Windows account (default).
     The app then uses "Trusted_Connection=yes".

  c) USE_WINDOWS_AUTH = False
     ...if you log in with a SQL Server username/password. Then also set
     SQL_USERNAME and SQL_PASSWORD (for example the "sa" account).
     Make sure that login is enabled under
     Security > Logins in SSMS, and that it can open GIS_Emergency_DB.

  d) ODBC_DRIVER -> "ODBC Driver 17 for SQL Server" (or 18) depending on
     what is installed on your machine.

Nothing else in app.py needs to change.


STEP 4 - Run the app in VS Code
-------------------------------
1. Open the project folder in VS Code (File > Open Folder).
2. Open the integrated terminal and run:

       python app.py

3. The terminal shows something like:
       * Running on http://127.0.0.1:5000
   Ctrl+Click that link, or open http://127.0.0.1:5000 in your browser.
4. You should see the header, the floating "Where are you?" panel,
   and the map with a red pin for every hospital and a blue pin for
   every pharmacy. Click a pin to see its popup details. The coloured
   buffer circles that used to surround each facility have been
   removed, so the streets stay readable.
5. Above the form there are two extra controls:
      - "Show on the map": All / Hospitals / Pharmacies. It draws only
        that kind of facility and "Find nearest" then searches only that
        kind, so the map never answers with a pharmacy when you asked
        for a hospital. The counts under the chips say how many pins are
        on the map.
      - "Pick start point on the map": click it, then click anywhere on
        the map. A green dot appears where you clicked and the closest
        facility is searched from that exact point. Drag the green dot
        to move the start, or press Clear to remove it. While the dot is
        on the map, clicking any red or blue pin draws the driving track
        from your point to that facility.
6. The "Where are you?" panel is a search box with a little form:
      - Governorate is OPTIONAL. Leave it on "All Egypt", or pick one to
        narrow the suggestion list.
      - Start typing the city, district or neighbourhood ("zam", "smo",
        "man"...). Matches appear immediately under the box and each row
        says what it is, e.g. "ZAMALEK   district, Cairo". Pick one with
        the mouse, or with the arrow keys and Enter.
      - You can also paste your own position as two numbers, e.g.
        "30.0610, 31.2200" (a comma, a semicolon or a space between
        them). The page then uses that exact point - no name lookup can
        be more precise - labels it by asking Nominatim in reverse, and
        still finds the nearest facility and the driving track.
      - Street and building number are optional extras that make the
        lookup more precise when OpenStreetMap knows that street.
   Choosing a suggestion answers straight away when the area is already
   known from the facility data; otherwise the page asks OpenStreetMap's
   Nominatim service and tells you which part of the address matched
   ("district centre", "street", "place"...). It shows the closest
   facility and how far it is, and draws the driving track (thick blue
   line) with the road distance and driving time. "Show the track" zooms
   to the route.
   In the five urban governorates (Cairo, Giza, Alexandria, Port Said,
   Suez) the list holds districts, because that is how those governorates
   are divided - Zamalek is a district of Cairo, not a city. The other
   governorates list their cities / markaz.
   "Use my location" uses the browser's GPS position instead and writes
   those coordinates into the search box, so you can see the point and
   search it again; browsers only allow GPS on http://127.0.0.1 or
   https://, so keep using the localhost address.
   Note: with no internet connection the page falls back to the average
   point of our facilities in that area (or the governorate centre) and
   says so in the answer. Map tiles and the driving track need a
   connection too.
7. Stop the server with Ctrl+C in the terminal.


Quick way to open the map (Windows)
-----------------------------------
After Steps 1-3 are done once, you do not need a terminal any more:

1. Double-click start_map.bat in the project folder.
2. It starts the Flask server in a small minimised window called
   "GIS Map Server" (unless it is already running) and opens
   http://127.0.0.1:5000 in your default browser.
3. To stop the server, close that "GIS Map Server" window or press
   Ctrl+C inside it.

Tip: right-click start_map.bat > "Show more options" > "Send to" >
"Desktop (create shortcut)" to keep it on your desktop.


Troubleshooting
---------------
"Could not load facilities from the database."
    -> The page loaded but the API call failed. Look at the VS Code
       terminal: the real pyodbc error is printed there.
    -> Usual causes: wrong SQL_SERVER instance name, wrong ODBC_DRIVER,
       Windows Authentication not allowed, or database.sql was not run.

"Data source name not found and no default driver specified"
    -> The ODBC driver name in ODBC_DRIVER is not installed on your PC.

Login failed for user '...'
    -> If USE_WINDOWS_AUTH = True, use a SQL login instead (set it to
       False) or grant your Windows user access to GIS_Emergency_DB.
       If it is already False, check SQL_USERNAME / SQL_PASSWORD, and in
       SSMS enable Server Properties > Security >
       "SQL Server and Windows Authentication mode", then restart SQL Server.

"Login timeout expired" / cannot connect
    -> Make sure the SQL Server service is running (SQL Server
       Configuration Manager) and that TCP/IP is enabled for the instance.

Map is blank or grey but the search panel still answers
    -> Leaflet and the map tiles are loaded from the internet. Check your
       connection; the OSM tiles need online access.

Port 5000 already in use
    -> Close the other Flask app, or change port=5000 near the bottom of
       app.py (e.g. port=5001) and open the new address.

Port 5000 shows "Access denied" in Windows
    -> Windows sometimes reserves port 5000. Running on another port
       (e.g. 5001) is the quickest fix.

"Driving track unavailable - the dashed line shows the straight-line distance."
    -> The routing service (router.project-osrm.org) could not be reached,
       or it found no road between the two points. The dashed straight
       line and the distance in the panel are still correct; try again
       later or check your internet connection.

How it works (for the presentation)
-----------------------------------
1. database.sql stores each facility with a latitude, longitude and a
   buffer_radius_meters value in SQL Server.
2. app.py reads those rows with pyodbc and returns them as JSON from
   /api/facilities (no ORM, just one SELECT statement).
3. index.html calls that endpoint with fetch(), then for each record:
      - L.marker() places the point symbol,
      - bindPopup() shows name / category / phone.
   The buffer circles are no longer drawn. The radius is still stored in
   SQL Server (buffer_radius_meters), it is simply not shown on the map.
4. The map is built from that same JSON: one marker per facility. There
   is no side list - the floating "Where are you?" panel is the only
   control, so the map gets the whole screen.
5. The filter chips do not reload anything: applyFilter() adds or
   removes the markers that are already in memory, so switching between
   all (1,244) / hospitals (685) / pharmacies (559) is instant.
6. "Pick start point" stores the point you clicked in startPoint and
   puts a draggable green dot there. Every route starts from that stored
   point, whether it comes from "Find nearest" or from clicking a pin,
   because a route always needs a "from" and a "to".
7. The hospital rows of Cairo, Giza and 6th of October come from
   OpenStreetMap (amenity = hospital), so their names and coordinates
   are real. Every other area keeps generated sample rows, and those
   points are placed a few hundred meters apart around the area centre
   so the pins do not pile up on one spot.
5. The panel keeps a small table of the 27 governorates with their
   districts (urban governorates) or cities / markaz. Typing filters that
   table in the browser and shows the best matches, so the suggestions
   need no network call. The chosen place, plus the optional street and
   building number, becomes progressively simpler address strings sent to
   Nominatim; the first one that exists is used and reported. Those
   coordinates then go to /api/nearest, which runs a second SELECT that
   sorts the facilities by Haversine distance and returns only the closest
   one (optionally limited to hospitals or to pharmacies). The Geolocation
   API (navigator.geolocation) can replace the typed address when you
   click "Use my location".
6. The driving track is asked for separately from OSRM, the free routing
   service of OpenStreetMap. We send it the two points (where you are,
   and the nearest facility) and it answers with the real road line as
   GeoJSON. L.polyline() draws that line on the map, and the road length
   and time it reports are shown in the panel - they are usually a bit
   larger than the straight-line Haversine distance, because roads bend.
   If OSRM cannot answer, the dashed straight line stays, so the map
   never shows a broken result.
