"""
Builds the IS.467 project report from the university template layout:
title page, introduction, problem statement, objectives, and the five
website screenshots.
"""

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

OUT = "IS.467 Project Report - E Map.docx"

doc = Document()

# ---------- page + base style ----------
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.left_margin = Cm(2.5)
section.right_margin = Cm(2.5)
section.top_margin = Cm(2.5)
section.bottom_margin = Cm(2.5)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)


def centred(text, bold=False, size=12, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    return p


def body(text):
    p = doc.add_paragraph(text)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(10)
    return p


def heading(text):
    h = doc.add_heading(text, level=1)
    for run in h.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(16)
        run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(8)
    return h


# ---------- title page ----------
centred("Misr University for Science & Technology", bold=True, size=18, space_after=4)
centred("College of Information Technology", bold=True, size=15, space_after=4)
centred("Information Systems Department", bold=True, size=15, space_after=4)
centred("IS.467 (GIS)", bold=True, size=15, space_after=30)

centred("Project Title", bold=True, size=13, space_after=4)
centred("E Map", bold=True, size=26, space_after=2)
centred("Emergency Services & Pharmacy Coverage Buffer System", bold=True, size=13, space_after=30)

centred("Team Members", bold=True, size=15, space_after=8)
for number in range(1, 4):
    centred(f"{number}. ..............................................", size=13, space_after=6)

centred("Supervised by:", bold=True, size=14, space_after=4)
centred("Dr. Yasser Elhabibi", bold=True, size=13, space_after=2)
centred("T.A/ Mayar Adel", bold=True, size=13, space_after=18)
centred("Fall/2026-2027", bold=True, size=13)

doc.add_page_break()

# ---------- introduction ----------
heading("Introduction")
body(
    "E Map is a web based geographic information system that helps a person in Egypt find the "
    "nearest emergency service in a few seconds. The system keeps 1,244 facilities - 685 hospitals "
    "and 559 pharmacies - in a Microsoft SQL Server 2022 database, and draws every one of them on an "
    "OpenStreetMap base map as a marker. Clicking a marker opens a small card with the facility name, "
    "its category and its phone number, so the visitor can call directly from the map."
)
body(
    "The visitor does not need to know coordinates. He chooses a governorate if he wants to narrow the "
    "search, then he starts typing the city or district and the site suggests the matching places while "
    "he types. He may add a street and a building number to be more precise. The page looks the address "
    "up, sends the coordinates to the server, and the server answers with the single closest facility. "
    "The result card shows the facility, the straight line distance, and the driving track drawn on the "
    "map together with the road distance and an estimated driving time. A filter allows the search to be "
    "limited to hospitals or to pharmacies only, and the button \"Use my location\" takes the position "
    "from the browser instead of a typed address."
)
body(
    "The project is built with four layers: a frontend written in HTML5, CSS3, JavaScript and the "
    "Leaflet map library; a backend written in Python with the Flask framework; a relational database "
    "in Microsoft SQL Server 2022 read through pyodbc; and three free outside services, OpenStreetMap "
    "for the map tiles, Nominatim for the address lookup and OSRM for the driving route. None of these "
    "services needs an account or an API key, so the project runs on any computer that has Python and "
    "SQL Server installed."
)

# ---------- problem statement ----------
heading("Problem Statement")
body(
    "In an emergency a person usually knows the name of his street but not the name of the closest "
    "hospital or pharmacy, and he does not know which one is really near him, which one is open, or "
    "which phone number to call. Looking for that information on a general map application takes time "
    "and returns shops, restaurants and directions instead of one clear answer, while printed lists and "
    "social media pages show names without any location on a map."
)
body(
    "The same problem appears on the other side: the emergency facilities themselves are spread over "
    "the whole country and there is no single map that shows their distribution, so it is difficult to "
    "see which districts are covered and which districts are far from any service."
)
body(
    "E Map solves both sides of the problem. It puts all the facilities on one map, and it answers the "
    "only question that matters at that moment - which hospital or pharmacy is the closest to me, how "
    "far is it, and how do I drive there - with an address assistant that accepts the way people "
    "actually describe their place: governorate, city or district, street and building number."
)

# ---------- objectives ----------
heading("Objectives")
objectives = [
    "To design a relational database (GIS_Emergency_DB, table dbo.EmergencyFacilities) that stores the "
    "name, category, phone number, latitude, longitude and service radius of every facility, with "
    "constraints that keep the data clean.",
    "To fill the database with a realistic sample of 1,244 facilities spread over the Egyptian "
    "governorates, so the map is useful outside Cairo as well.",
    "To build an interactive map with Leaflet that shows all the facilities, a marker card for each one, "
    "and a category filter for hospitals and pharmacies.",
    "To let the user describe his location step by step - governorate, city or district with live "
    "suggestions while typing, street and building number - and to turn that description into "
    "coordinates, using our own place table first and the Nominatim service when the place is not in it.",
    "To calculate the nearest facility inside SQL Server with the Haversine formula, so the server "
    "returns only one row instead of sending all 1,244 rows to the browser.",
    "To show the answer clearly: the facility card, the straight line distance, and the driving track "
    "with its road distance and driving time from the OSRM service.",
    "To offer an alternative to typing, the \"Use my location\" button, which reads the position from "
    "the browser's Geolocation API.",
    "To keep the whole project free of paid services and API keys, and simple enough to run from Visual "
    "Studio Code with one command (python app.py).",
]
for item in objectives:
    p = doc.add_paragraph(item, style="List Number")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.4
    p.paragraph_format.space_after = Pt(6)

# ---------- screenshots ----------
shots = [
    ("Website Screen Shot #1",
     "The home page: the \"Where are you?\" assistant over the map, with the optional governorate "
     "list, the city / district box, the street and building number boxes, the category filter and the "
     "two buttons.",
     "screenshots/01-panel.png"),
    ("Website Screen Shot #2",
     "Typing in the city / district box: the suggestions appear while typing, and each row says what "
     "the place is (Mansoura is a city in Dakahlia, El Manial is a district of Cairo).",
     "screenshots/02-suggestions.png"),
    ("Website Screen Shot #3",
     "The answer: the closest facility to Zamalek, its category, its distance and phone number, the "
     "level of the address that matched, and the driving track with road distance and time.",
     "screenshots/03-result-card.png"),
    ("Website Screen Shot #4",
     "The driving track on the map: the thick blue line is the real road route returned by OSRM "
     "between the visitor's position and the chosen facility.",
     "screenshots/04-map-track.png"),
    ("Website Screen Shot #5",
     "A facility card on the map: clicking any marker shows the name, the category and the phone "
     "number of that hospital or pharmacy.",
     "screenshots/05-pharmacy-card.png"),
]

for title, caption, image in shots:
    doc.add_page_break()
    heading(title)
    p = doc.add_paragraph(caption)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(8)
    doc.add_picture(image, width=Cm(11))

doc.save(OUT)
print("saved:", OUT)
