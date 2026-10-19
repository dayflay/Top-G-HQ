import csv, json, os, webbrowser #libraries for map
from collections import defaultdict

#Use 1st one if on windows, 2nd one if on mac. File directory always needs to be checked.

#DIR = r"C:\Users\dobrz\ut-transfer-data"   #CHANGE THIS TO YOUR DIRECTORY WHERE YOU HAVE MAP DATA
DIR = "/Users/dylan/Desktop/ut transfer data" 



OUT = os.path.join(DIR, "ut_transfer_map.html")   #to run locally/to implement in website change this

def read(name):
    with open(os.path.join(DIR, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):   
        return None

def credits(x): #find credits
    total = sum(n for n in (num(p.strip()) for p in (x or "").split("|")) if n) #strips line to get credit amount
    return "" if not total else (str(int(total)) if total == int(total) else str(total))

def clean(x):
    return " ".join((x or "").replace(";3 credits", "").strip(" |").split())  #cleans up credit line to be displayable

eq = defaultdict(list)
first = {}
for r in read("ut_transfer_equivalencies.csv"):  #getting parts from CSV to use in logic
    sid = r["SourceInstitutionId"] 
    first.setdefault(sid, r)
    eq[sid].append([clean(r["SourceCourses"]), credits(r["SrcCredits"]),
                    clean(r["UTCourses"]), credits(r["UTCredits"]),
                    1 if r["Notes"].strip() else 0])

schools, skipped = [], [] 
for r in read("ut_transfer_institutions.csv"):
    sid = r["InstitutionId"]
    if sid not in eq:
        continue
    lat, lon = num(r["Latitude"]), num(r["Longitude"])
    if lat is None or lon is None:
        lat, lon = num(first[sid]["SourceLatitude"]), num(first[sid]["SourceLongitude"])
    if lat is None or lon is None:                                                            #For building the map, will find all info and display on map
        skipped.append(r["Name"])  #saving schools without coordinates to tell user they are not displayed
        continue
    web = r["WebSiteUrl"].strip().lower() 
    if web and not web.startswith("http"):
        web = "https://" + web  #fail casing for website w/ no header
    rows = sorted(eq[sid], key=lambda e: e[0].lower())
    schools.append({"id": sid, "n": r["Name"].strip(), "c": r["City"].strip(), "s": r["State"].strip(),
                    "lat": lat, "lon": lon, "w": web, "t": r["Control"].strip(), "e": rows})

data = json.dumps(schools, separators=(",", ":")).replace("</", "<\\/")  #got help for lots of this json stuff since we didn't have much experience

HTML = r"""<!doctype html>       #Creating map embed (Needed help writing this actual HTML/map embed)
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UTampa Transfer Map</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.5.3/MarkerCluster.min.css">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.5.3/MarkerCluster.Default.min.css">
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; color: #1d1d1f; }   
  #map { position: absolute; inset: 0; right: 0; transition: right .2s; }
  body.open #map { right: min(560px, 100vw); }
  #search { position: absolute; top: 12px; left: 56px; z-index: 1000; width: min(380px, calc(100vw - 72px)); }
  #search input { width: 100%; padding: 10px 14px; font-size: 15px; border: 1px solid #ccc; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,.15); }
  #results { background: #fff; border-radius: 8px; margin-top: 4px; box-shadow: 0 2px 8px rgba(0,0,0,.15); max-height: 320px; overflow: auto; }
  #results div { padding: 8px 14px; cursor: pointer; font-size: 14px; border-bottom: 1px solid #eee; }
  #results div:hover, #results div.active { background: #fdecec; }
  #results small { color: #777; }
  #panel { position: absolute; top: 0; right: 0; bottom: 0; width: min(560px, 100vw); background: #fff; z-index: 1001;
           box-shadow: -2px 0 12px rgba(0,0,0,.2); display: none; flex-direction: column; }
  body.open #panel { display: flex; }
  #panel header { padding: 16px 18px 12px; background: #c8102e; color: #fff; position: relative; }
  #panel h2 { margin: 0 32px 4px 0; font-size: 19px; }
  #panel header a { color: #ffd; }
  #panel .meta { font-size: 13px; opacity: .92; }
  #close { position: absolute; top: 10px; right: 12px; background: none; border: 0; color: #fff; font-size: 26px; cursor: pointer; line-height: 1; }
  #filter { margin: 12px 18px 6px; padding: 8px 12px; font-size: 14px; border: 1px solid #ccc; border-radius: 6px; }
  #count { margin: 0 18px 8px; font-size: 12px; color: #666; }
  #tablewrap { overflow: auto; flex: 1; padding: 0 18px 18px; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th { position: sticky; top: 0; background: #f4f4f4; text-align: left; padding: 7px 6px; border-bottom: 2px solid #ddd; }
  td { padding: 7px 6px; border-bottom: 1px solid #eee; vertical-align: top; }
  td.cr { color: #777; white-space: nowrap; text-align: center; }
  td.arrow { color: #c8102e; font-weight: bold; }
  .warn { color: #b26a00; cursor: help; }
  .dot { width: 12px; height: 12px; border-radius: 50%; background: #c8102e; border: 2px solid #fff; box-shadow: 0 0 2px rgba(0,0,0,.6); }
  .ut { font-size: 26px; line-height: 26px; text-align: center; color: #c8102e; text-shadow: 0 0 3px #fff, 0 0 3px #fff; }
  .legend { background: #fff; padding: 8px 10px; border-radius: 6px; font-size: 12px; box-shadow: 0 1px 5px rgba(0,0,0,.3); }
</style>
</head>
<body>
<div id="map"></div>
<div id="search"><input id="q" placeholder="Search a college..." autocomplete="off"><div id="results"></div></div>    #For searching
<div id="panel">
  <header><button id="close" title="Close">&times;</button><h2 id="pname"></h2><div class="meta" id="pmeta"></div></header>
  <input id="filter" placeholder="Filter courses (e.g. ENGL, Calculus, MAT 260)...">
  <div id="count"></div>
  <div id="tablewrap"><table><thead><tr><th>Course at this school</th><th>Cr</th><th></th><th>UTampa equivalent</th><th>Cr</th></tr></thead><tbody id="rows"></tbody></table></div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.5.3/leaflet.markercluster.min.js"></script>
<script>
const SCHOOLS = __DATA__;
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));

const map = L.map("map", { worldCopyJump: true }).setView([33, -90], 4);
L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}", {
  maxZoom: 19, attribution: "Tiles &copy; Esri &mdash; Esri, HERE, Garmin, USGS, NGA, EPA, USDA, NPS"
}).addTo(map);

const UT = [27.9461, -82.4664];
L.marker(UT, { icon: L.divIcon({ className: "", html: '<div class="ut">\u2605</div>', iconSize: [26, 26], iconAnchor: [13, 13] }), zIndexOffset: 1000 })
  .bindTooltip("<b>The University of Tampa</b>").addTo(map);

const cluster = L.markerClusterGroup({ showCoverageOnHover: false, maxClusterRadius: 45 });
const dot = L.divIcon({ className: "", html: '<div class="dot"></div>', iconSize: [12, 12], iconAnchor: [6, 6] });
const markers = {};
SCHOOLS.forEach(s => {
  const m = L.marker([s.lat, s.lon], { icon: dot })
    .bindTooltip(`<b>${esc(s.n)}</b><br>${esc(s.c)}${s.c && s.s ? ", " : ""}${esc(s.s)}<br>${s.e.length} equivalencies`)
    .on("click", () => openSchool(s));
  markers[s.id] = m;
  cluster.addLayer(m);
});
map.addLayer(cluster);

const legend = L.control({ position: "bottomleft" });
legend.onAdd = () => {
  const d = L.DomUtil.create("div", "legend");
  d.innerHTML = `<b>${SCHOOLS.length}</b> colleges &middot; <b>${SCHOOLS.reduce((a, s) => a + s.e.length, 0).toLocaleString()}</b> equivalencies<br><span style="color:#c8102e">\u2605</span> University of Tampa &middot; click a dot for courses`;
  return d;
};
legend.addTo(map);

let current = null;
const $ = id => document.getElementById(id);

function openSchool(s) {
  current = s;
  document.body.classList.add("open");
  $("pname").textContent = s.n;
  const place = [s.c, s.s].filter(Boolean).join(", ");
  const miles = Math.round(map.distance([s.lat, s.lon], UT) / 1609.34);
  $("pmeta").innerHTML = [esc(place), esc(s.t), `${miles.toLocaleString()} mi from UT`,
    s.w ? `<a href="${esc(s.w)}" target="_blank" rel="noopener">${esc(s.w.replace(/^https?:\/\//, ""))}</a>` : ""]
    .filter(Boolean).join(" &middot; ");
  $("filter").value = "";
  renderRows();
  setTimeout(() => map.invalidateSize(), 250);
}

function renderRows() {
  const f = $("filter").value.trim().toLowerCase();
  const rows = current.e.filter(r => !f || (r[0] + " " + r[2]).toLowerCase().includes(f));
  $("count").textContent = `${rows.length} of ${current.e.length} equivalencies`;
  $("rows").innerHTML = rows.map(r => `<tr>
    <td>${esc(r[0])}</td><td class="cr">${esc(r[1])}</td><td class="arrow">\u2192</td>
    <td>${esc(r[2])}${r[4] ? ' <span class="warn" title="Under review - check with UTampa that this is still valid">\u26A0</span>' : ""}</td>
    <td class="cr">${esc(r[3])}</td></tr>`).join("");
}

$("filter").addEventListener("input", renderRows);
$("close").onclick = () => { document.body.classList.remove("open"); setTimeout(() => map.invalidateSize(), 250); };

let hits = [], active = -1;
function showResults() {
  const q = $("q").value.trim().toLowerCase();
  hits = q.length < 2 ? [] : SCHOOLS.filter(s => (s.n + " " + s.c + " " + s.s).toLowerCase().includes(q)).slice(0, 12);
  active = -1;
  $("results").innerHTML = hits.map((s, i) =>
    `<div data-i="${i}">${esc(s.n)}<br><small>${esc([s.c, s.s].filter(Boolean).join(", "))} &middot; ${s.e.length} equivalencies</small></div>`).join("");
}
function pick(i) {
  const s = hits[i];
  if (!s) return;
  $("q").value = s.n;
  $("results").innerHTML = "";
  cluster.zoomToShowLayer(markers[s.id], () => markers[s.id].openTooltip());
  openSchool(s);
}
$("q").addEventListener("input", showResults);
$("q").addEventListener("keydown", e => {
  const items = $("results").children;
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault();
    active = Math.max(0, Math.min(hits.length - 1, active + (e.key === "ArrowDown" ? 1 : -1)));
    [...items].forEach((d, i) => d.classList.toggle("active", i === active));
  } else if (e.key === "Enter") {
    pick(active >= 0 ? active : 0);
  } else if (e.key === "Escape") {
    $("results").innerHTML = "";
  }
});
$("results").addEventListener("click", e => {
  const d = e.target.closest("[data-i]");
  if (d) pick(+d.dataset.i);
});
</script>
</body>
</html>
"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(HTML.replace("__DATA__", data))

print(f"Mapped {len(schools)} colleges, {sum(len(s['e']) for s in schools):,} equivalencies")  #display how many colleges and classes were found
if skipped:
    print("No coordinates (left off map):", ", ".join(skipped))  #for schools w/ no coords/not on map let user know 
print("Saved:", OUT)
webbrowser.open("file:///" + OUT.replace("\\", "/"))    #Opens map
