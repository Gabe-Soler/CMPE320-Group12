"""Generates a black-and-white UML-style class diagram (HTML/SVG) for Board, I'm Bored."""
import html, sys, textwrap

OUT = sys.argv[1]
W, GAP, X0 = 320, 92, 40
COLS = [X0 + i * (W + GAP) for i in range(7)]
LH, PAD, WRAP = 19, 10, 40
NAME_H = 30

# (key, row, col, stereotype, name, attributes, methods)
BOXES = [
    # Front-End (row -1: screens, row 0: modules they use)
    ("SchedulePage", -1, 2, "component", "SchedulePage  (SchedulePage.tsx)",
     ["-mode: Mode", "-entries: ScheduleEntry[]", "-draft: ScheduleEntry[]", "-gapDate: string",
      "-pickGap: FreePeriod | null"],
     ["+SchedulePage(locations, onFind, onBack)", "-onUpload(file): Promise<void>", "-confirmDraft(): void",
      "-startSearch(gap): void", "-runSearch(): void"]),
    ("App", -1, 3, "component", "App  (App.tsx)",
     ["-step: Step", "-time: number", "-location: string", "-locations: Location[]", "-selected: Activity | null",
      "-search: ActivityQuery"],
     ["+Home(), Finder(), Results(), Detail()", "-useActivities(search): Load"]),
    ("parseTimetable", 0, 1, "module", "parseTimetable  (schedule/)",
     ["+ExtractedPdf { items, entries, ... }", "+PdfExtractError"],
     ["+extractPdfFile(file, options): Promise<ExtractedPdf>", "+parseTimetable(items): ParseResult",
      "+ocrTimetablePage(page, lib, pageNumber): Promise<OcrPageResult>",
      "+detectTimetableGrid(raster): TimetableGrid", "+detectGreenClassBlocks(raster): ClassRect[]"]),
    ("time", 0, 2, "module", "time  (schedule/)",
     ["+ScheduleEntry { title, days, startTime, endTime, location, ... }",
      "+FreePeriod { date, startMinute, endMinute, minutes, ... }"],
     ["+freePeriods(entries, options): FreePeriod[]", "+scheduleSearchFromGap(gap, fromId, toId, locations)",
      "+resolveLandmark(text, locations): LandmarkMatch", "+loadSchedule(): StoredSchedule | null",
      "+saveSchedule(entries): StoredSchedule", "+parseClock(raw): ClockParse"]),
    ("api", 0, 3, "module", "api  (api.ts)",
     ["+Location { id, name }", "+Activity { id, name, place, walk, ... }",
      "+ActivityQuery { minutes, locationId, at, destinationId, until, buffer }"],
     ["+fetchLocations(signal?): Promise<Location[]>",
      "+fetchActivities(minutes, locationId, signal?, extra?): Promise<Activity[]>"]),
    # Web / API layer
    ("static_site", 1, 0, "module", "static_site", [],
     ["+register_static_site(app, web_root): void"]),
    ("main", 1, 1, "module", "main", [],
     ["+main(): int", "-resolve_port(): uint16_t", "-env_or(name, fallback): string", "-load_logged(file, loader)"]),
    ("AppData", 1, 2, "struct", "AppData",
     ["+recommender: Recommender", "+locations: vector<Location>"], []),
    ("api_routes", 1, 3, "module", "api_routes", [],
     ["+register_api_routes(app, data): void", "-handle_activities(data, req): response",
      "-parse_minutes(text): optional<int>", "-parse_buffer(text): optional<int>",
      "-parse_until(text, now): optional<Minute>", "-find_location(locations, id): const Location*"]),
    ("json_views", 1, 4, "module", "json_views", [],
     ["+locations_json(locations): wvalue", "+activities_json(query, suggestions): wvalue",
      "-availability(s): string", "-reason(s): string"]),
    ("local_clock", 1, 5, "module", "local_clock", [],
     ["+now_in_kingston(): LocalTime", "+parse_local_datetime(text): optional<LocalTime>"]),
    # Recommendation layer
    ("Query", 2, 0, "struct", "Query",
     ["+minutes: int", "+from: const Location*", "+now: LocalTime", "+to: const Location*",
      "+until: optional<Minute>", "+arrivalBuffer: int"], []),
    ("Recommender", 2, 1, None, "Recommender",
     ["-activities_: vector<Activity>", "-config_: RecommenderConfig"],
     ["+Recommender(activities, config)", "+recommend(query): vector<Suggestion>",
      "+activities(): const vector<Activity>&", "-evaluate(activity, query, budget): optional<Suggestion>"]),
    ("Suggestion", 2, 2, "struct", "Suggestion",
     ["+activity: const Activity*", "+walk: int", "+walkAfter: int", "+wait: int", "+startsAt: Minute",
      "+window: TimeRange",
      "+total: int", "+budget: int"], []),
    ("Activity", 2, 3, "struct", "Activity",
     ["+id: int", "+name, category, description, place: string", "+where: GeoPoint", "+duration: int",
      "+cost: Cost", "+schedule: Schedule"], []),
    ("Cost", 2, 4, "enum", "Cost", ["Unknown", "Free", "Low  ($)", "High  ($$)"],
     ["+parse_cost(text): Cost", "+to_string(cost): string_view"]),
    ("Location", 2, 5, "struct", "Location",
     ["+id: string", "+name: string", "+point: optional<GeoPoint>"], []),
    ("LocalTime", 3, 0, "struct", "LocalTime",
     ["+date: DateKey", "+weekday: int", "+minute: Minute"], []),
    ("RecommenderConfig", 3, 1, "struct", "RecommenderConfig",
     ["+campusCentre: GeoPoint", "+maxWalkFromCampus: int", "+openEndedFrom: int", "+openEndedBudget: int"], []),
    ("geo", 3, 2, "module", "geo", [],
     ["+distance_m(a, b): double", "+walk_minutes(from, to): int"]),
    ("Schedule", 3, 3, None, "Schedule",
     ["-week_: array<vector<TimeRange>, 7>", "-first_: DateKey", "-last_: DateKey"],
     ["+set_day(weekday, ranges): void", "+limit_to_dates(first, last): void",
      "+ranges_on(date, weekday): const vector<TimeRange>&", "+is_empty(): bool"]),
    ("TimeRange", 3, 4, "struct", "TimeRange",
     ["+start: Minute", "+end: Minute"], ["+is_all_day(): bool"]),
    ("GeoPoint", 3, 5, "struct", "GeoPoint", ["+lat: double", "+lng: double"], []),
    # Data access layer
    ("LoadResult", 4, 1, "struct", "LoadResult<T>",
     ["+items: vector<T>", "+warnings: vector<string>"], []),
    ("schedule_fns", 4, 2, "module", "schedule (parsing)", [],
     ["+parse_clock(text): optional<Minute>", "+parse_day_hours(text): optional<vector<TimeRange>>",
      "+parse_date(text): optional<DateKey>", "+weekday_of(date): int", "+format_clock_12h(minute): string"]),
    ("data_loader", 4, 3, "module", "data_loader", [],
     ["+load_activities(file): LoadResult<Activity>", "+load_locations(file): LoadResult<Location>",
      "+parse_activities(in): LoadResult<Activity>", "+parse_locations(in): LoadResult<Location>"]),
    ("csv", 4, 4, "module", "csv", [],
     ["+parse_csv(in): vector<CsvRow>", "+field(row, index): string_view"]),
    ("CsvHeader", 4, 5, None, "CsvHeader",
     ["-lowered_: vector<string>"], ["+CsvHeader(header)", "+find(names): optional<size_t>"]),
    # Data
    ("ActivitiesCsv", 5, 3, "file", "Activities.csv",
     ["Name, Category, Description, Place", "lat, lng, duration, cost", "mon, tue, wed, thurs, fri, sat, sun",
      "date"], []),
    ("LocationsCsv", 5, 4, "file", "locations.csv", ["id, name, lat, lng"], []),
]

# (from, to, label, kind) kind: "h" adjacent horizontal, "v" vertical/channel
LINKS = [
    ("App", "SchedulePage", "shows", "h"),
    ("App", "api", "calls", "v"),
    ("SchedulePage", "time", "uses", "v"),
    ("SchedulePage", "parseTimetable", "reads PDF with", "v"),
    ("parseTimetable", "time", "uses", "h"),
    ("api", "api_routes", "HTTP GET /api/... (JSON)", "v"),
    ("main", "static_site", "registers", "h"),
    ("main", "AppData", "creates", "h"),
    ("api_routes", "AppData", "reads", "h"),
    ("api_routes", "json_views", "formats with", "h"),
    ("api_routes", "local_clock", "gets time", "up"),
    ("AppData", "Recommender", "owns", "v"),
    ("AppData", "Location", "owns", "v"),
    ("Recommender", "Query", "", "h"),
    ("Recommender", "Suggestion", "returns", "h"),
    ("Suggestion", "Activity", "", "h"),
    ("Activity", "Cost", "", "h"),
    ("Query", "LocalTime", "", "v"),
    ("Recommender", "RecommenderConfig", "", "v"),
    ("Recommender", "geo", "uses", "v"),
    ("Activity", "Schedule", "", "v"),
    ("Schedule", "TimeRange", "", "h"),
    ("Location", "GeoPoint", "", "v"),
    ("data_loader", "schedule_fns", "uses", "h"),
    ("data_loader", "csv", "uses", "h"),
    ("data_loader", "LoadResult", "returns", "up"),
    ("data_loader", "CsvHeader", "", "up"),
    ("data_loader", "ActivitiesCsv", "reads", "v"),
    ("data_loader", "LocationsCsv", "reads", "v"),
]

def wrap(lines):
    out = []
    for line in lines:
        out += textwrap.wrap(line, WRAP, subsequent_indent="   ") or [""]
    return out

# Measure boxes
info = {}
for key, row, col, stereo, name, attrs, meths in BOXES:
    a, m = wrap(attrs), wrap(meths)
    head = NAME_H + (LH if stereo else 0)
    ah = max(1, len(a)) * LH + PAD * 2 if (a or stereo not in ("module",)) else LH + PAD
    if stereo == "module" and not a: ah = 16
    mh = len(m) * LH + PAD * 2 if m else (16 if stereo not in ("file",) else 0)
    info[key] = dict(row=row, col=col, stereo=stereo, name=name, a=a, m=m, head=head, ah=ah, mh=mh,
                     h=head + ah + mh, x=COLS[col])

ROW_GAP = 120
rows = sorted({v["row"] for v in info.values()})
TOP = 205
row_y, y = {}, TOP
for r in rows:
    row_y[r] = y
    y += max(v["h"] for v in info.values() if v["row"] == r) + ROW_GAP
row_h = {r: max(v["h"] for v in info.values() if v["row"] == r) for r in rows}
for v in info.values(): v["y"] = row_y[v["row"]]
HEIGHT = y - ROW_GAP + 70
WIDTH = COLS[5] + W + 60

svg = []
def t(x, y, s, cls="", anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{html.escape(s)}</text>')

# Package frames
FRAMES = [("Front-End  (React + TypeScript)", [-1, 0]),("Back-End  (C++17, Crow)", [1, 2, 3, 4]), ("Data (CSV files)", [5])]
for label, rs in FRAMES:
    xs = [v["x"] for v in info.values() if v["row"] in rs]
    fx, fy = min(xs) - 18, row_y[rs[0]] - 52
    fw = max(xs) + W + 18 - fx
    fh = row_y[rs[-1]] + row_h[rs[-1]] + 30 - fy
    tw = len(label) * 8.3 + 24
    svg.append(f'<path d="M{fx},{fy} h{tw} v-26 h-{tw} z" class="frame"/>')
    svg.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" class="frame"/>')
    t(fx + 10, fy - 8, label, "pkg")
LAYERS = {1: "Web / API layer", 2: "Recommendation layer", 4: "Data access layer"}
for r, label in LAYERS.items():
    t(COLS[5] + W, row_y[r] - 10, label, "layer", "end")

# Boxes
for k, v in info.items():
    x, y, h = v["x"], v["y"], v["h"]
    svg.append(f'<rect x="{x}" y="{y}" width="{W}" height="{h}" class="box"/>')
    yy = y + 21
    if v["stereo"]:
        t(x + W / 2, yy, f"<<{v['stereo']}>>", "stereo", "middle"); yy += LH
    t(x + W / 2, yy, v["name"], "name", "middle")
    y1 = y + v["head"]
    svg.append(f'<line x1="{x}" y1="{y1}" x2="{x+W}" y2="{y1}" class="div"/>')
    for i, line in enumerate(v["a"]): t(x + 12, y1 + PAD + 14 + i * LH, line, "mem")
    if v["mh"]:
        y2 = y1 + v["ah"]
        svg.append(f'<line x1="{x}" y1="{y2}" x2="{x+W}" y2="{y2}" class="div"/>')
        for i, line in enumerate(v["m"]): t(x + 12, y2 + PAD + 14 + i * LH, line, "mem")

# Links
def path(points):
    return "M" + " L".join(f"{px},{py}" for px, py in points)

chan_used = {}
for a, b, label, kind in LINKS:
    A, B = info[a], info[b]
    if kind == "h":
        ym = A["y"] + min(A["h"], B["h"]) / 2 if A["row"] == B["row"] else A["y"] + 40
        ym = A["y"] + 78
        if B["x"] > A["x"]: p = [(A["x"] + W, ym), (B["x"], ym)]
        else: p = [(A["x"], ym), (B["x"] + W, ym)]
        svg.append(f'<path d="{path(p)}" class="link"/>')
        if label: t((p[0][0] + p[1][0]) / 2, ym - 6, label, "lbl", "middle")
        continue
    if kind == "up":  # same row, route through the channel above the row
        n = chan_used.get(("above", A["row"]), 0); chan_used[("above", A["row"])] = n + 1
        cy = A["y"] - 26 - n * 18
        ax = A["x"] + W / 2 + (-40 - n * 20 if B["x"] < A["x"] else 40 + n * 20)
        bx = B["x"] + W / 2
        p = [(ax, A["y"]), (ax, cy), (bx, cy), (bx, B["y"])]
        svg.append(f'<path d="{path(p)}" class="link"/>')
        if label: t((ax + bx) / 2, cy - 6, label, "lbl", "middle")
        continue
    if kind == "down2":  # same row, route through the channel below the row
        base = A["y"] + row_h[A["row"]]
        n = chan_used.get(("below", A["row"]), 0); chan_used[("below", A["row"])] = n + 1
        cy = base + 28 + n * 14
        ax = A["x"] + W / 2 + (-60 if B["x"] < A["x"] else 60)
        bx = B["x"] + W / 2
        p = [(ax, A["y"] + A["h"]), (ax, cy), (bx, cy), (bx, B["y"] + B["h"])]
        svg.append(f'<path d="{path(p)}" class="link"/>')
        if label: t(bx + 8, cy - 6, label, "lbl")
        continue
    # vertical (down one row), via channel if columns differ
    start_y = A["y"] + A["h"]
    end_y = B["y"]
    if A["col"] == B["col"]:
        ax = A["x"] + W / 2
        p = [(ax, start_y), (ax, end_y)]
        ly = (start_y + end_y) / 2 + 4
        if B["row"] == 5: ly = end_y - 12
        if A["row"] == 0 and B["row"] == 1: ly = end_y - 62  # in the gap between the two package frames
        lx = ax + 8
    else:
        n = chan_used.get(("down", A["row"]), 0); chan_used[("down", A["row"])] = n + 1
        cy = row_y[B["row"]] - (25 if B["row"] == 5 else 40 + n * 14)
        off = -50 if B["x"] < A["x"] else 50
        ax, bx = A["x"] + W / 2 + off, B["x"] + W / 2
        p = [(ax, start_y), (ax, cy), (bx, cy), (bx, end_y)]
        lx, ly = bx + 8, cy - 6
    svg.append(f'<path d="{path(p)}" class="link"/>')
    if label: t(lx, ly, label, "lbl")

doc = f"""<!doctype html><html><head><meta charset="utf-8"><title>Class Diagram</title><style>
html,body{{margin:0;background:#fff}}
svg{{display:block;font-family:Arial,Helvetica,sans-serif}}
.title{{font-size:28px;font-weight:700;fill:#000}}
.sub{{font-size:15px;fill:#000}}
.box{{fill:#fff;stroke:#000;stroke-width:1.6}}
.div{{stroke:#000;stroke-width:1.2}}
.name{{font-size:16px;font-weight:700;fill:#000}}
.stereo{{font-size:14px;font-weight:700;fill:#000}}
.mem{{font-size:14px;fill:#111}}
.link{{fill:none;stroke:#000;stroke-width:1.3;marker-end:url(#arr)}}
.lbl{{font-size:12.5px;fill:#000;font-style:italic}}
.frame{{fill:none;stroke:#000;stroke-width:1.2}}
.pkg{{font-size:14px;font-weight:700;fill:#000}}
.layer{{font-size:13px;fill:#000;font-style:italic}}
</style></head><body>
<svg width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="arr" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs>
<text x="40" y="50" class="title">Board, I'm Bored: System Architecture (Class Diagram)</text>
<text x="40" y="78" class="sub">+ public   - private   &lt;&lt;module&gt;&gt; = file of free functions   Arrows point from the part that uses to the part being used.</text>
{chr(10).join(svg)}
</svg></body></html>"""
open(OUT, "w").write(doc)
print(WIDTH, HEIGHT)
