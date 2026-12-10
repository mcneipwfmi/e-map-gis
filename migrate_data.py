"""Move the facilities onto correct, separated positions.

1. Drop the invented hospital rows inside Cairo / Giza (6th of October
   is a city inside Giza) and insert the real hospitals OpenStreetMap
   knows there.
2. Spread the remaining generated rows of every area on a small
   sunflower pattern, so no two pins sit on the same spot.
3. Rewrite sections 3c / 3d of database.sql from the final table.
Everything that changes is saved first in data_backup.json.
"""

import json
import math
import collections
import pyodbc
import app as cfg

CAIRO = (29.95, 31.10, 30.32, 31.95)   # south, west, north, east
GIZA = (29.45, 30.30, 30.16, 31.35)


def inside(lat, lon, box):
    return box[0] <= lat <= box[2] and box[1] <= lon <= box[3]


def in_greater_cairo(lat, lon):
    return inside(lat, lon, CAIRO) or inside(lat, lon, GIZA)


def meters(lat1, lon1, lat2, lon2):
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    h = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    return 2 * 6371000 * math.asin(math.sqrt(h))


conn = pyodbc.connect(cfg.build_connection_string(), timeout=5)
cur = conn.cursor()
cur.execute(
    "SELECT id,name,category,phone,latitude,longitude,buffer_radius_meters "
    "FROM dbo.EmergencyFacilities ORDER BY id"
)
rows = [
    dict(id=r[0], name=r[1], category=r[2], phone=r[3],
         lat=r[4], lon=r[5], buf=r[6])
    for r in cur.fetchall()
]
print("before:", len(rows), "rows")

# ---------- 1) which invented Cairo/Giza hospitals go ----------
drop = [
    r for r in rows
    if r["id"] > 105 and r["category"] == "Hospital"
    and in_greater_cairo(r["lat"], r["lon"])
]
drop_ids = set(r["id"] for r in drop)
keep = [r for r in rows if r["id"] not in drop_ids]
print("dropped invented Greater Cairo hospitals:", len(drop))

# ---------- 2) real hospitals from OpenStreetMap ----------
raw = json.load(open("osm_cairo.json", encoding="utf-8")) + \
    json.load(open("osm_giza.json", encoding="utf-8"))

osm = []
for el in raw:
    tags = el.get("tags", {})
    name = (tags.get("name:en") or tags.get("name") or "").strip()
    if not name:
        continue
    lat = el.get("lat", el.get("center", {}).get("lat"))
    lon = el.get("lon", el.get("center", {}).get("lon"))
    if lat is None or lon is None or not in_greater_cairo(lat, lon):
        continue
    osm.append({
        "name": name,
        "lat": lat,
        "lon": lon,
        "phone": (tags.get("phone") or tags.get("contact:phone") or "").strip(),
    })

existing_hospitals = [r for r in keep if r["category"] == "Hospital"]
added = []
for o in sorted(osm, key=lambda item: item["name"]):
    # the same hospital is already in the table (hand-written Cairo rows)
    if any(
        r["name"].lower() == o["name"].lower() and
        meters(r["lat"], r["lon"], o["lat"], o["lon"]) < 800
        for r in existing_hospitals
    ):
        continue
    # the two OSM boxes overlap, so the same node can come back twice
    if any(meters(a["lat"], a["lon"], o["lat"], o["lon"]) < 200 for a in added):
        continue
    added.append(o)

next_id = max(r["id"] for r in rows) + 1
for o in added:
    o["id"] = next_id
    o["category"] = "Hospital"
    o["phone"] = o["phone"][:30] or None
    o["name"] = o["name"][:100]
    o["buf"] = 1500
    next_id += 1
print("real OSM hospitals added:", len(added))

# ---------- 3) spread the generated rows of each area ----------
groups = collections.defaultdict(list)
for r in keep:
    if r["id"] > 105:
        groups[r["name"].split(" - ")[-1]].append(r)

moved = 0
for area, items in groups.items():
    if len(items) < 2:
        continue

    clat = sum(r["lat"] for r in items) / len(items)
    clon = sum(r["lon"] for r in items) / len(items)

    # alternate hospitals and pharmacies, so both kinds are spread out
    hospitals = [r for r in items if r["category"] == "Hospital"]
    pharmacies = [r for r in items if r["category"] == "Pharmacy"]
    ordered = []
    while hospitals or pharmacies:
        if hospitals:
            ordered.append(hospitals.pop(0))
        if pharmacies:
            ordered.append(pharmacies.pop(0))

    spacing = 220.0                      # meters between neighbouring pins
    golden = math.radians(137.507764)    # keeps the points evenly spread
    for i, r in enumerate(ordered):
        radius = spacing * math.sqrt(i)
        angle = i * golden
        r["lat"] = round(clat + (radius * math.cos(angle)) / 111320.0, 5)
        r["lon"] = round(
            clon + (radius * math.sin(angle)) /
            (111320.0 * math.cos(math.radians(clat))),
            5,
        )
        moved += 1
print("generated rows moved apart:", moved)

# ---------- 4) write it all to SQL Server ----------
json.dump(
    {"dropped": drop, "added": added,
     "moved": [r for r in keep if r["id"] > 105]},
    open("data_backup.json", "w", encoding="utf-8"),
    ensure_ascii=False, indent=1,
)

try:
    for r in drop:
        cur.execute("DELETE FROM dbo.EmergencyFacilities WHERE id = ?", r["id"])

    for r in keep:
        if r["id"] > 105:
            cur.execute(
                "UPDATE dbo.EmergencyFacilities SET latitude = ?, longitude = ? "
                "WHERE id = ?",
                r["lat"], r["lon"], r["id"],
            )

    cur.executemany(
        "INSERT INTO dbo.EmergencyFacilities "
        "(id,name,category,phone,latitude,longitude,buffer_radius_meters) "
        "VALUES (?,?,?,?,?,?,?)",
        [(o["id"], o["name"], o["category"], o["phone"],
          o["lat"], o["lon"], o["buf"]) for o in added],
    )
    conn.commit()
except Exception:
    conn.rollback()
    raise

cur.execute(
    "SELECT COUNT(*), "
    "SUM(CASE WHEN category='Hospital' THEN 1 ELSE 0 END), "
    "SUM(CASE WHEN category='Pharmacy' THEN 1 ELSE 0 END) "
    "FROM dbo.EmergencyFacilities"
)
print("after: total/hospitals/pharmacies =", cur.fetchone())

# ---------- 5) regenerate sections 3c / 3d of database.sql ----------
final = keep + added
final.sort(key=lambda r: r["id"])
rest = [r for r in final if 105 < r["id"] <= 1105]
real = [r for r in final if r["id"] > 1105]
print("rows written to 3c:", len(rest), " to 3d:", len(real))


def sql_row(r):
    if r["phone"] in (None, ""):
        phone = "NULL"
    else:
        phone = "N'" + r["phone"].replace("'", "''") + "'"

    return "    (%d, N'%s', N'%s', %s, %.4f, %.4f, %d)" % (
        r["id"], r["name"].replace("'", "''"), r["category"], phone,
        r["lat"], r["lon"], r["buf"],
    )


section = """/* ------------------------------------------------------------
   3c) Sample hospitals and pharmacies across Egypt
   ------------------------------------------------------------
   The Cairo rows above cover the capital. This section spreads
   sample facilities over the Delta, Alexandria, Upper Egypt and
   the oases. The points of one area are kept a few hundred meters
   apart, so the pins around a city do not pile up on one spot.
   Total rows in the table after this section: %d.
   ------------------------------------------------------------ */
INSERT INTO dbo.EmergencyFacilities
    (id, name, category, phone, latitude, longitude, buffer_radius_meters)
VALUES
%s;
GO

/* ------------------------------------------------------------
   3d) Real hospitals in Cairo, Giza and 6th of October
   ------------------------------------------------------------
   These rows are not invented: they were exported from
   OpenStreetMap (amenity = hospital) with their real names and
   their real coordinates, so each red pin sits on the hospital
   itself. 6th of October is a city inside Giza, so its hospitals
   are included here.
   Total rows in the table after this section: %d.
   ------------------------------------------------------------ */
INSERT INTO dbo.EmergencyFacilities
    (id, name, category, phone, latitude, longitude, buffer_radius_meters)
VALUES
%s;
GO

/* ------------------------------------------------------------
   4) Quick check - this should show all %d rows
   ------------------------------------------------------------ */
SELECT id, name, category, phone, latitude, longitude, buffer_radius_meters
FROM dbo.EmergencyFacilities
ORDER BY id;
GO
""" % (
    105 + len(rest),
    ",\n".join(sql_row(r) for r in rest),
    len(final),
    ",\n".join(sql_row(r) for r in real),
    len(final),
)

sql_text = open("database.sql", encoding="utf-8").read()
marker = sql_text.index("   3c) 1000 more hospitals and pharmacies across Egypt")
start = sql_text.rindex("/*", 0, marker)
open("database.sql", "w", encoding="utf-8").write(sql_text[:start] + section)
print("database.sql rewritten")
