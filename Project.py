import heapq
import tkinter as tk
from tkinter import ttk, messagebox, font
import math

# ─────────────────────────────────────────────────────────────
#   CONSTANTS
# ─────────────────────────────────────────────────────────────
USD_TO_PKR = 280


# ─────────────────────────────────────────────────────────────
#   DATA STRUCTURES  (unchanged from your original DSA logic)
# ─────────────────────────────────────────────────────────────

class FlightNode:
    """One node in the linked-list of outgoing flights."""
    def __init__(self, to_city, price_usd):
        self.to_city   = to_city
        self.price_usd = price_usd
        self.next      = None


class FlightList:
    """Singly-linked list holding all outgoing flights from one airport."""
    def __init__(self):
        self.head = None

    def add_flight(self, to_city, price_usd):
        new_node      = FlightNode(to_city, price_usd)
        new_node.next = self.head
        self.head     = new_node

    def all_flights(self):
        current = self.head
        while current:
            yield current.to_city, current.price_usd
            current = current.next


class FlightSystem:
    """Core flight graph + Dijkstra's algorithm."""
    def __init__(self):
        self.airports     = {}   # code → FlightList
        self.airport_info = {}   # code → {country, name}

    # ── airport management ──────────────────────────────────
    def add_airport(self, code, country, name=""):
        code = code.upper()
        if code not in self.airports:
            self.airports[code]     = FlightList()
            self.airport_info[code] = {"country": country, "name": name}

    def remove_airport(self, code):
        code = code.upper()
        if code not in self.airports:
            return False
        # Remove from airports dict
        del self.airports[code]
        del self.airport_info[code]
        # Remove all flights pointing TO this airport
        for fl in self.airports.values():
            prev, curr = None, fl.head
            while curr:
                if curr.to_city == code:
                    if prev:
                        prev.next = curr.next
                    else:
                        fl.head = curr.next
                else:
                    prev = curr
                curr = curr.next
        return True

    # ── flight management ───────────────────────────────────
    def add_flight(self, from_code, to_code, price_usd):
        from_code, to_code = from_code.upper(), to_code.upper()
        if from_code not in self.airports or to_code not in self.airports:
            return False, f"Airport missing: {from_code} or {to_code}"
        self.airports[from_code].add_flight(to_code, price_usd)
        return True, "OK"

    def remove_flight(self, from_code, to_code):
        from_code, to_code = from_code.upper(), to_code.upper()
        if from_code not in self.airports:
            return False
        fl = self.airports[from_code]
        prev, curr = None, fl.head
        while curr:
            if curr.to_city == to_code:
                if prev:
                    prev.next = curr.next
                else:
                    fl.head = curr.next
                return True
            prev = curr
            curr = curr.next
        return False

    def get_all_flights(self):
        """Return list of (from, to, price_usd) for every flight."""
        rows = []
        for code, fl in self.airports.items():
            for to_city, price in fl.all_flights():
                rows.append((code, to_city, price))
        return rows

    # ── Dijkstra ────────────────────────────────────────────
    def find_cheapest_path(self, start, goal):
        start, goal = start.upper(), goal.upper()
        if start not in self.airports or goal not in self.airports:
            return None, None, "Error: One or both airports do not exist."

        min_cost = {city: float('inf') for city in self.airports}
        min_cost[start] = 0
        came_from = {city: None for city in self.airports}
        pq = [(0, start)]

        while pq:
            cost_so_far, city = heapq.heappop(pq)
            if cost_so_far > min_cost[city]:
                continue
            if city == goal:
                break
            for next_city, flight_price in self.airports[city].all_flights():
                new_cost = cost_so_far + flight_price
                if new_cost < min_cost[next_city]:
                    min_cost[next_city] = new_cost
                    came_from[next_city] = city
                    heapq.heappush(pq, (new_cost, next_city))

        if min_cost[goal] == float('inf'):
            return None, None, f"No route found from {start} to {goal}."

        # Reconstruct path
        path, node = [], goal
        while node is not None:
            path.append(node)
            node = came_from[node]
        path.reverse()
        return path, min_cost[goal], "OK"


# ─────────────────────────────────────────────────────────────
#   DEFAULT DATA  – pre-loaded airports & flights
# ─────────────────────────────────────────────────────────────

def build_default_system():
    fs = FlightSystem()

    airports = [
        ("KHI", "Pakistan",      "Karachi"),
        ("LHE", "Pakistan",      "Lahore"),
        ("ISB", "Pakistan",      "Islamabad"),
        ("DXB", "UAE",           "Dubai"),
        ("AUH", "UAE",           "Abu Dhabi"),
        ("DOH", "Qatar",         "Doha"),
        ("RUH", "Saudi Arabia",  "Riyadh"),
        ("JED", "Saudi Arabia",  "Jeddah"),
        ("LHR", "UK",            "London Heathrow"),
        ("CDG", "France",        "Paris CDG"),
        ("FRA", "Germany",       "Frankfurt"),
        ("IST", "Turkey",        "Istanbul"),
        ("BKK", "Thailand",      "Bangkok"),
        ("KUL", "Malaysia",      "Kuala Lumpur"),
        ("SIN", "Singapore",     "Singapore Changi"),
        ("PEK", "China",         "Beijing"),
        ("JFK", "USA",           "New York JFK"),
        ("ORD", "USA",           "Chicago O'Hare"),
        ("LAX", "USA",           "Los Angeles"),
        ("SYD", "Australia",     "Sydney"),
        ("NBO", "Kenya",         "Nairobi"),
        ("CAI", "Egypt",         "Cairo"),
        ("MUM", "India",         "Mumbai"),
        ("DEL", "India",         "New Delhi"),
    ]
    for code, country, name in airports:
        fs.add_airport(code, country, name)

    flights = [
        # Pakistan domestic
        ("KHI","LHE",  80), ("LHE","KHI",  80),
        ("KHI","ISB",  90), ("ISB","KHI",  90),
        ("LHE","ISB",  60), ("ISB","LHE",  60),
        # Pakistan → Gulf
        ("KHI","DXB", 150), ("DXB","KHI", 150),
        ("KHI","DOH", 160), ("DOH","KHI", 160),
        ("KHI","AUH", 155), ("AUH","KHI", 155),
        ("KHI","RUH", 170), ("RUH","KHI", 170),
        ("KHI","JED", 180), ("JED","KHI", 180),
        ("LHE","DXB", 180), ("DXB","LHE", 180),
        ("ISB","DXB", 175), ("DXB","ISB", 175),
        # Gulf ↔ Europe
        ("DXB","LHR", 400), ("LHR","DXB", 400),
        ("DXB","CDG", 420), ("CDG","DXB", 420),
        ("DXB","FRA", 410), ("FRA","DXB", 410),
        ("DOH","LHR", 390), ("LHR","DOH", 390),
        ("DOH","IST", 250), ("IST","DOH", 250),
        # Europe internal
        ("LHR","CDG", 120), ("CDG","LHR", 120),
        ("LHR","FRA", 130), ("FRA","LHR", 130),
        ("CDG","FRA",  90), ("FRA","CDG",  90),
        ("IST","CDG", 200), ("CDG","IST", 200),
        ("IST","FRA", 190), ("FRA","IST", 190),
        # Asia
        ("DXB","BKK", 300), ("BKK","DXB", 300),
        ("DXB","KUL", 280), ("KUL","DXB", 280),
        ("DXB","SIN", 320), ("SIN","DXB", 320),
        ("BKK","SIN", 150), ("SIN","BKK", 150),
        ("KUL","SIN",  80), ("SIN","KUL",  80),
        ("SIN","PEK", 350), ("PEK","SIN", 350),
        ("BKK","PEK", 300), ("PEK","BKK", 300),
        # India
        ("KHI","MUM", 120), ("MUM","KHI", 120),
        ("KHI","DEL", 110), ("DEL","KHI", 110),
        ("MUM","DXB", 200), ("DXB","MUM", 200),
        ("DEL","DXB", 210), ("DXB","DEL", 210),
        # USA
        ("LHR","JFK", 500), ("JFK","LHR", 500),
        ("LHR","ORD", 490), ("ORD","LHR", 490),
        ("CDG","JFK", 510), ("JFK","CDG", 510),
        ("JFK","LAX", 200), ("LAX","JFK", 200),
        ("JFK","ORD", 180), ("ORD","JFK", 180),
        # Australia & Africa
        ("SIN","SYD", 400), ("SYD","SIN", 400),
        ("DXB","SYD", 600), ("SYD","DXB", 600),
        ("DXB","NBO", 350), ("NBO","DXB", 350),
        ("DXB","CAI", 200), ("CAI","DXB", 200),
        ("CAI","LHR", 300), ("LHR","CAI", 300),
        ("NBO","LHR", 450), ("LHR","NBO", 450),
    ]
    for f, t, p in flights:
        fs.add_flight(f, t, p)

    return fs


# ─────────────────────────────────────────────────────────────
#   COLOUR PALETTE  (aviation dark-mode theme)
# ─────────────────────────────────────────────────────────────

C = {
    "bg":        "#0D1117",   # near-black background
    "panel":     "#161B22",   # card / panel
    "border":    "#30363D",   # subtle border
    "accent":    "#58A6FF",   # electric blue accent
    "accent2":   "#3FB950",   # green for success
    "warn":      "#F78166",   # red/orange for errors
    "gold":      "#E3B341",   # gold for price highlights
    "text":      "#E6EDF3",   # primary text
    "subtext":   "#8B949E",   # secondary / muted
    "row_even":  "#161B22",
    "row_odd":   "#1C2128",
    "hover":     "#21262D",
    "select":    "#1F3A5F",
}

FONT_TITLE  = ("Courier New", 22, "bold")
FONT_HEAD   = ("Courier New", 12, "bold")
FONT_BODY   = ("Courier New", 11)
FONT_SMALL  = ("Courier New", 9)
FONT_MONO   = ("Courier New", 10)


# ─────────────────────────────────────────────────────────────
#   HELPER WIDGETS
# ─────────────────────────────────────────────────────────────

class StyledButton(tk.Button):
    def __init__(self, parent, text, command=None, variant="primary", **kw):
        colors = {
            "primary":  (C["accent"],  C["bg"],    C["accent"]),
            "success":  (C["accent2"], C["bg"],    C["accent2"]),
            "danger":   (C["warn"],    C["bg"],    C["warn"]),
            "ghost":    (C["panel"],   C["subtext"],C["border"]),
        }
        bg, fg, ab = colors.get(variant, colors["primary"])
        super().__init__(
            parent, text=text, command=command,
            bg=bg, fg=C["bg"] if variant != "ghost" else C["text"],
            activebackground=ab, activeforeground=C["bg"],
            font=FONT_HEAD, relief="flat", cursor="hand2",
            padx=14, pady=6, bd=0, **kw
        )
        self.bind("<Enter>", lambda e: self.config(bg=self._darken(bg)))
        self.bind("<Leave>", lambda e: self.config(bg=bg))

    @staticmethod
    def _darken(hex_color):
        r = int(hex_color[1:3], 16)
        g = int(hex_color[3:5], 16)
        b = int(hex_color[5:7], 16)
        r, g, b = max(0, r-30), max(0, g-30), max(0, b-30)
        return f"#{r:02x}{g:02x}{b:02x}"


class LabeledEntry(tk.Frame):
    """A label + entry field combo with consistent styling."""
    def __init__(self, parent, label, width=14, **kw):
        super().__init__(parent, bg=C["panel"], **kw)
        tk.Label(self, text=label, bg=C["panel"], fg=C["subtext"],
                 font=FONT_SMALL).pack(anchor="w")
        self.var = tk.StringVar()
        self.entry = tk.Entry(
            self, textvariable=self.var,
            bg=C["bg"], fg=C["text"], insertbackground=C["accent"],
            relief="flat", font=FONT_MONO, width=width,
            highlightthickness=1, highlightbackground=C["border"],
            highlightcolor=C["accent"]
        )
        self.entry.pack(fill="x")

    def get(self):   return self.var.get().strip()
    def set(self, v): self.var.set(v)
    def clear(self): self.var.set("")


class SectionHeader(tk.Frame):
    def __init__(self, parent, title, **kw):
        super().__init__(parent, bg=C["bg"], **kw)
        tk.Label(self, text=title, bg=C["bg"], fg=C["accent"],
                 font=FONT_HEAD).pack(side="left")
        tk.Frame(self, bg=C["border"], height=1).pack(
            side="left", fill="x", expand=True, padx=(10, 0), pady=8)


# ─────────────────────────────────────────────────────────────
#   CANVAS MAP  (drawn with tkinter Canvas)
# ─────────────────────────────────────────────────────────────

# Approximate (lon, lat) → we map to canvas pixels
AIRPORT_COORDS = {
    "KHI": (67.0, 24.9),   "LHE": (74.4, 31.5),   "ISB": (73.1, 33.7),
    "DXB": (55.4, 25.2),   "AUH": (54.6, 24.4),   "DOH": (51.6, 25.3),
    "RUH": (46.7, 24.7),   "JED": (39.2, 21.7),
    "LHR": (-0.5, 51.5),   "CDG": (2.5,  48.9),   "FRA": (8.6,  50.0),
    "IST": (28.8, 41.0),
    "BKK": (100.7,13.7),   "KUL": (101.7, 3.1),   "SIN": (103.9, 1.4),
    "PEK": (116.6,40.1),
    "JFK": (-73.8,40.6),   "ORD": (-87.9,41.9),   "LAX": (-118.4,33.9),
    "SYD": (151.2,-33.9),
    "NBO": (36.8, -1.3),   "CAI": (31.4, 30.1),
    "MUM": (72.9, 19.1),   "DEL": (77.1, 28.6),
}

def ll_to_xy(lon, lat, W, H, pad=40):
    """Mercator-ish lon/lat → pixel."""
    x = (lon + 180) / 360 * (W - 2*pad) + pad
    lat_r = math.radians(lat)
    merc  = math.log(math.tan(math.pi/4 + lat_r/2))
    y = (H - 2*pad) - (merc + 3.0) / 6.0 * (H - 2*pad) + pad
    return x, y


class MapCanvas(tk.Canvas):
    DOT   = 6
    HDOT  = 9

    def __init__(self, parent, fs: FlightSystem, **kw):
        super().__init__(parent, bg=C["bg"], highlightthickness=0, **kw)
        self.fs          = fs
        self.path_codes  = []
        self.bind("<Configure>", self._on_resize)
        self._tooltip    = None
        self.bind("<Motion>", self._on_motion)

    def set_path(self, path_codes):
        self.path_codes = path_codes or []
        self.redraw()

    def _on_resize(self, event):
        self.redraw()

    def redraw(self):
        self.delete("all")
        W, H = self.winfo_width(), self.winfo_height()
        if W < 10 or H < 10:
            return

        # Draw all flight edges (faint)
        drawn = set()
        for from_c, fl in self.fs.airports.items():
            if from_c not in AIRPORT_COORDS:
                continue
            for to_c, _ in fl.all_flights():
                if to_c not in AIRPORT_COORDS:
                    continue
                key = tuple(sorted([from_c, to_c]))
                if key in drawn:
                    continue
                drawn.add(key)
                x1, y1 = ll_to_xy(*AIRPORT_COORDS[from_c], W, H)
                x2, y2 = ll_to_xy(*AIRPORT_COORDS[to_c],   W, H)
                self.create_line(x1, y1, x2, y2,
                                 fill=C["border"], width=1, dash=(2, 4))

        # Draw path edges (highlighted)
        if len(self.path_codes) >= 2:
            for i in range(len(self.path_codes) - 1):
                a, b = self.path_codes[i], self.path_codes[i+1]
                if a in AIRPORT_COORDS and b in AIRPORT_COORDS:
                    x1, y1 = ll_to_xy(*AIRPORT_COORDS[a], W, H)
                    x2, y2 = ll_to_xy(*AIRPORT_COORDS[b], W, H)
                    self.create_line(x1, y1, x2, y2,
                                     fill=C["gold"], width=2, arrow="last",
                                     arrowshape=(10, 12, 4))

        # Draw airport dots
        for code, (lon, lat) in AIRPORT_COORDS.items():
            x, y = ll_to_xy(lon, lat, W, H)
            on_path = code in self.path_codes
            r  = self.HDOT if on_path else self.DOT
            fc = C["accent"] if on_path else C["subtext"]
            self.create_oval(x-r, y-r, x+r, y+r,
                             fill=fc, outline=C["bg"], width=1.5,
                             tags=(f"dot_{code}",))
            offset = 10 if on_path else 8
            self.create_text(x, y - offset, text=code,
                             fill=C["text"] if on_path else C["subtext"],
                             font=FONT_SMALL if not on_path else ("Courier New", 9, "bold"))

    def _on_motion(self, event):
        W, H = self.winfo_width(), self.winfo_height()
        found = None
        for code, (lon, lat) in AIRPORT_COORDS.items():
            x, y = ll_to_xy(lon, lat, W, H)
            if abs(event.x - x) < 10 and abs(event.y - y) < 10:
                found = code
                break
        # destroy old tooltip
        if self._tooltip:
            self._tooltip.destroy()
            self._tooltip = None
        if found and found in self.fs.airport_info:
            info = self.fs.airport_info[found]
            tip  = tk.Toplevel(self)
            tip.wm_overrideredirect(True)
            tip.geometry(f"+{event.x_root+12}+{event.y_root+12}")
            tk.Label(
                tip, text=f"  {found} – {info.get('name','')}  \n  {info.get('country','')}  ",
                bg=C["panel"], fg=C["text"], font=FONT_SMALL,
                relief="flat", bd=0,
                highlightbackground=C["border"], highlightthickness=1
            ).pack()
            self._tooltip = tip


# ─────────────────────────────────────────────────────────────
#   MAIN APPLICATION WINDOW
# ─────────────────────────────────────────────────────────────

class FlightApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.fs = build_default_system()
        self.title("✈  Flight Route Finder  — DSA Project")
        self.configure(bg=C["bg"])
        self.geometry("1280x800")
        self.minsize(1000, 680)
        self._build_ui()

    # ── UI skeleton ─────────────────────────────────────────
    def _build_ui(self):
        # ── top title bar ──
        header = tk.Frame(self, bg=C["panel"], height=54)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="✈  FLIGHT ROUTE FINDER",
                 bg=C["panel"], fg=C["accent"], font=FONT_TITLE).pack(side="left", padx=20)
        tk.Label(header,
                 text="Dijkstra's Shortest-Path  |  Linked-List Graph  |  DSA Project",
                 bg=C["panel"], fg=C["subtext"], font=FONT_SMALL).pack(side="left", padx=4)

        # ── notebook (tabs) ──
        style = ttk.Style(self)
        style.theme_use("default")
        style.configure("TNotebook",
                        background=C["bg"], borderwidth=0, tabmargins=0)
        style.configure("TNotebook.Tab",
                        background=C["panel"], foreground=C["subtext"],
                        font=FONT_HEAD, padding=(16, 8), borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", C["bg"])],
                  foreground=[("selected", C["accent"])])

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=0, pady=0)

        self.tab_search   = tk.Frame(nb, bg=C["bg"])
        self.tab_airports = tk.Frame(nb, bg=C["bg"])
        self.tab_flights  = tk.Frame(nb, bg=C["bg"])
        self.tab_map      = tk.Frame(nb, bg=C["bg"])

        nb.add(self.tab_search,   text="  🔍 Route Search  ")
        nb.add(self.tab_airports, text="  🏢 Airports  ")
        nb.add(self.tab_flights,  text="  🛫 Flights  ")
        nb.add(self.tab_map,      text="  🗺  World Map  ")

        self._build_search_tab()
        self._build_airports_tab()
        self._build_flights_tab()
        self._build_map_tab()

    # ── status bar ──────────────────────────────────────────
    def _status(self, msg, colour=None):
        if hasattr(self, "_statusbar"):
            self._statusbar.config(text=msg,
                                   fg=colour or C["subtext"])

    # ═════════════════════════════════════════════════════════
    #   TAB 1 – Route Search
    # ═════════════════════════════════════════════════════════
    def _build_search_tab(self):
        tab = self.tab_search
        pad = dict(padx=20, pady=10)

        # ── left panel (inputs) ──
        left = tk.Frame(tab, bg=C["panel"], width=300)
        left.pack(side="left", fill="y", padx=(16,0), pady=16)
        left.pack_propagate(False)

        tk.Label(left, text="FIND CHEAPEST ROUTE",
                 bg=C["panel"], fg=C["accent"], font=FONT_HEAD).pack(anchor="w", **pad)

        self.src_entry = LabeledEntry(left, "FROM (airport code)", width=16)
        self.src_entry.pack(fill="x", padx=16, pady=(4, 8))

        self.dst_entry = LabeledEntry(left, "TO (airport code)", width=16)
        self.dst_entry.pack(fill="x", padx=16, pady=(0, 12))

        StyledButton(left, "  SEARCH ROUTE  →", self._do_search,
                     variant="primary").pack(padx=16, pady=4, fill="x")
        StyledButton(left, "  Clear", self._clear_search,
                     variant="ghost").pack(padx=16, pady=4, fill="x")

        # currency info
        tk.Frame(left, bg=C["border"], height=1).pack(fill="x", padx=12, pady=16)
        tk.Label(left, text="CONVERSION RATE",
                 bg=C["panel"], fg=C["subtext"], font=FONT_SMALL).pack(anchor="w", padx=16)
        tk.Label(left, text=f"1 USD = {USD_TO_PKR} PKR",
                 bg=C["panel"], fg=C["gold"], font=FONT_HEAD).pack(anchor="w", padx=16)

        # airport list shortcut
        tk.Frame(left, bg=C["border"], height=1).pack(fill="x", padx=12, pady=12)
        tk.Label(left, text="AVAILABLE AIRPORTS",
                 bg=C["panel"], fg=C["subtext"], font=FONT_SMALL).pack(anchor="w", padx=16)
        listbox = tk.Listbox(
            left, bg=C["bg"], fg=C["text"], font=FONT_SMALL,
            relief="flat", selectbackground=C["select"],
            highlightthickness=0, bd=0, height=12
        )
        self._ap_listbox = listbox
        listbox.pack(fill="both", expand=True, padx=16, pady=(4, 16))
        self._refresh_ap_listbox()

        # ── right panel (result) ──
        right = tk.Frame(tab, bg=C["bg"])
        right.pack(side="left", fill="both", expand=True, padx=16, pady=16)

        SectionHeader(right, "ROUTE RESULT").pack(fill="x")

        self.result_frame = tk.Frame(right, bg=C["bg"])
        self.result_frame.pack(fill="both", expand=True)
        self._show_empty_result()

        # status bar at bottom
        self._statusbar = tk.Label(
            tab, text="Ready.", bg=C["panel"], fg=C["subtext"],
            font=FONT_SMALL, anchor="w", padx=12, pady=4
        )
        self._statusbar.pack(side="bottom", fill="x")

    def _refresh_ap_listbox(self):
        if not hasattr(self, "_ap_listbox"):
            return
        self._ap_listbox.delete(0, "end")
        for code in sorted(self.fs.airports.keys()):
            info = self.fs.airport_info.get(code, {})
            self._ap_listbox.insert("end",
                f" {code}  {info.get('name','')[:16]}")

    def _show_empty_result(self):
        for w in self.result_frame.winfo_children():
            w.destroy()
        tk.Label(self.result_frame,
                 text="\n\n✈\n\nEnter airport codes above\nand press SEARCH ROUTE",
                 bg=C["bg"], fg=C["subtext"], font=FONT_BODY,
                 justify="center").pack(expand=True)

    def _clear_search(self):
        self.src_entry.clear()
        self.dst_entry.clear()
        self._show_empty_result()
        if hasattr(self, "map_canvas"):
            self.map_canvas.set_path([])

    def _do_search(self):
        src = self.src_entry.get().upper()
        dst = self.dst_entry.get().upper()
        if not src or not dst:
            messagebox.showwarning("Input needed",
                                   "Please fill in both FROM and TO airport codes.")
            return

        path, total_usd, msg = self.fs.find_cheapest_path(src, dst)

        for w in self.result_frame.winfo_children():
            w.destroy()

        if path is None:
            tk.Label(self.result_frame, text=f"\n⚠  {msg}",
                     bg=C["bg"], fg=C["warn"], font=FONT_BODY).pack(expand=True)
            self._status(msg, C["warn"])
            return

        total_pkr = total_usd * USD_TO_PKR
        self._status(f"Route found: {' → '.join(path)}   |   ${total_usd:,.0f} USD", C["accent2"])

        # Update map
        if hasattr(self, "map_canvas"):
            self.map_canvas.set_path(path)

        # ── result card ──
        card = tk.Frame(self.result_frame, bg=C["panel"],
                        highlightbackground=C["border"], highlightthickness=1)
        card.pack(fill="x", padx=0, pady=(8,0))

        # top: from → to
        top = tk.Frame(card, bg=C["panel"])
        top.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(top, text=src, bg=C["panel"], fg=C["accent"],
                 font=("Courier New", 28, "bold")).pack(side="left")
        tk.Label(top, text="  ──────✈──────  ",
                 bg=C["panel"], fg=C["subtext"], font=FONT_HEAD).pack(side="left")
        tk.Label(top, text=dst, bg=C["panel"], fg=C["accent"],
                 font=("Courier New", 28, "bold")).pack(side="left")

        tk.Frame(card, bg=C["border"], height=1).pack(fill="x", padx=20)

        # stops
        stops_frame = tk.Frame(card, bg=C["panel"])
        stops_frame.pack(fill="x", padx=20, pady=10)
        tk.Label(stops_frame, text="ROUTE:",
                 bg=C["panel"], fg=C["subtext"], font=FONT_SMALL).pack(side="left", padx=(0,8))
        for i, code in enumerate(path):
            if i > 0:
                tk.Label(stops_frame, text=" → ",
                         bg=C["panel"], fg=C["subtext"], font=FONT_BODY).pack(side="left")
            col = C["gold"] if code in (src, dst) else C["text"]
            tk.Label(stops_frame, text=code,
                     bg=C["panel"], fg=col, font=FONT_HEAD).pack(side="left")

        # price block
        price_frame = tk.Frame(card, bg=C["bg"])
        price_frame.pack(fill="x", padx=20, pady=(4, 20))
        tk.Label(price_frame, text=f"$ {total_usd:,.0f}",
                 bg=C["bg"], fg=C["gold"],
                 font=("Courier New", 32, "bold")).pack(side="left")
        tk.Label(price_frame, text=" USD",
                 bg=C["bg"], fg=C["subtext"], font=FONT_HEAD).pack(side="left", pady=8)
        tk.Label(price_frame, text=f"   ≈  PKR {total_pkr:,.0f}",
                 bg=C["bg"], fg=C["subtext"], font=FONT_HEAD).pack(side="left", pady=8)

        # per-leg breakdown
        SectionHeader(self.result_frame, "LEG-BY-LEG BREAKDOWN").pack(fill="x", pady=(12,4))
        cols = ("From", "To", "Price (USD)", "Price (PKR)")
        tree = ttk.Treeview(self.result_frame, columns=cols,
                            show="headings", height=min(len(path)-1, 10))
        self._style_treeview(tree, cols)
        running = 0
        for i in range(len(path) - 1):
            a, b = path[i], path[i+1]
            # Find direct price
            leg_price = None
            for to_c, pr in self.fs.airports[a].all_flights():
                if to_c == b:
                    leg_price = pr
                    break
            if leg_price is None:
                leg_price = 0
            running += leg_price
            tree.insert("", "end",
                        values=(a, b, f"${leg_price:,}", f"PKR {leg_price*USD_TO_PKR:,}"))
        tree.pack(fill="x", padx=0)
        tk.Label(self.result_frame,
                 text=f"Total stops: {len(path)-1}   |   Airports visited: {len(path)}",
                 bg=C["bg"], fg=C["subtext"], font=FONT_SMALL).pack(anchor="w", pady=6)

    # ═════════════════════════════════════════════════════════
    #   TAB 2 – Airports
    # ═════════════════════════════════════════════════════════
    def _build_airports_tab(self):
        tab = self.tab_airports

        # ── left: add/remove form ──
        left = tk.Frame(tab, bg=C["panel"], width=280)
        left.pack(side="left", fill="y", padx=(16, 0), pady=16)
        left.pack_propagate(False)

        tk.Label(left, text="MANAGE AIRPORTS",
                 bg=C["panel"], fg=C["accent"], font=FONT_HEAD).pack(anchor="w", padx=16, pady=(14,6))

        self.ap_code    = LabeledEntry(left, "Airport Code (e.g. KHI)", width=16)
        self.ap_country = LabeledEntry(left, "Country", width=16)
        self.ap_name    = LabeledEntry(left, "City / Airport Name", width=16)
        for w in (self.ap_code, self.ap_country, self.ap_name):
            w.pack(fill="x", padx=16, pady=4)

        StyledButton(left, "  + Add Airport", self._add_airport,
                     variant="success").pack(fill="x", padx=16, pady=(10, 4))
        StyledButton(left, "  – Remove Selected", self._remove_airport,
                     variant="danger").pack(fill="x", padx=16, pady=4)

        # ── right: treeview ──
        right = tk.Frame(tab, bg=C["bg"])
        right.pack(side="left", fill="both", expand=True, padx=16, pady=16)

        SectionHeader(right, "ALL AIRPORTS").pack(fill="x")
        cols = ("Code", "Name", "Country")
        self.ap_tree = ttk.Treeview(right, columns=cols, show="headings")
        self._style_treeview(self.ap_tree, cols)
        for c, w in zip(cols, (80, 220, 160)):
            self.ap_tree.column(c, width=w)
        self.ap_tree.pack(fill="both", expand=True)
        self._refresh_ap_tree()

    def _add_airport(self):
        code    = self.ap_code.get().upper()
        country = self.ap_country.get()
        name    = self.ap_name.get()
        if not code or not country:
            messagebox.showwarning("Missing fields", "Code and Country are required.")
            return
        self.fs.add_airport(code, country, name)
        self._refresh_ap_tree()
        self._refresh_ap_listbox()
        self._refresh_fl_dropdowns()
        for w in (self.ap_code, self.ap_country, self.ap_name):
            w.clear()
        self._status(f"Airport {code} added.", C["accent2"])

    def _remove_airport(self):
        sel = self.ap_tree.selection()
        if not sel:
            messagebox.showinfo("Select row", "Please select an airport row first.")
            return
        code = self.ap_tree.item(sel[0])["values"][0]
        if not messagebox.askyesno("Confirm", f"Remove airport {code} and all its flights?"):
            return
        self.fs.remove_airport(code)
        self._refresh_ap_tree()
        self._refresh_fl_tree()
        self._refresh_ap_listbox()
        self._refresh_fl_dropdowns()
        self._status(f"Airport {code} removed.", C["warn"])

    def _refresh_ap_tree(self):
        for row in self.ap_tree.get_children():
            self.ap_tree.delete(row)
        for code in sorted(self.fs.airports.keys()):
            info = self.fs.airport_info.get(code, {})
            self.ap_tree.insert("", "end", values=(
                code, info.get("name", ""), info.get("country", "")
            ))

    # ═════════════════════════════════════════════════════════
    #   TAB 3 – Flights
    # ═════════════════════════════════════════════════════════
    def _build_flights_tab(self):
        tab = self.tab_flights

        left = tk.Frame(tab, bg=C["panel"], width=300)
        left.pack(side="left", fill="y", padx=(16, 0), pady=16)
        left.pack_propagate(False)

        tk.Label(left, text="MANAGE FLIGHTS",
                 bg=C["panel"], fg=C["accent"], font=FONT_HEAD).pack(anchor="w", padx=16, pady=(14, 6))

        codes = sorted(self.fs.airports.keys())

        tk.Label(left, text="From", bg=C["panel"],
                 fg=C["subtext"], font=FONT_SMALL).pack(anchor="w", padx=16)
        self.fl_from_var = tk.StringVar(value=codes[0] if codes else "")
        self.fl_from_cb  = ttk.Combobox(left, textvariable=self.fl_from_var,
                                         values=codes, state="readonly", font=FONT_MONO)
        self.fl_from_cb.pack(fill="x", padx=16, pady=(0, 8))

        tk.Label(left, text="To", bg=C["panel"],
                 fg=C["subtext"], font=FONT_SMALL).pack(anchor="w", padx=16)
        self.fl_to_var = tk.StringVar(value=codes[1] if len(codes) > 1 else "")
        self.fl_to_cb  = ttk.Combobox(left, textvariable=self.fl_to_var,
                                       values=codes, state="readonly", font=FONT_MONO)
        self.fl_to_cb.pack(fill="x", padx=16, pady=(0, 8))

        self.fl_price = LabeledEntry(left, "Price (USD)", width=16)
        self.fl_price.pack(fill="x", padx=16, pady=(0, 12))

        style = ttk.Style()
        style.configure("TCombobox",
                        fieldbackground=C["bg"],
                        background=C["bg"],
                        foreground=C["text"],
                        selectbackground=C["select"])

        StyledButton(left, "  + Add Flight", self._add_flight,
                     variant="success").pack(fill="x", padx=16, pady=4)
        StyledButton(left, "  – Remove Selected", self._remove_flight,
                     variant="danger").pack(fill="x", padx=16, pady=4)

        right = tk.Frame(tab, bg=C["bg"])
        right.pack(side="left", fill="both", expand=True, padx=16, pady=16)

        SectionHeader(right, "ALL FLIGHTS").pack(fill="x")
        cols = ("From", "To", "USD", "PKR")
        self.fl_tree = ttk.Treeview(right, columns=cols, show="headings")
        self._style_treeview(self.fl_tree, cols)
        for c, w in zip(cols, (80, 80, 100, 140)):
            self.fl_tree.column(c, width=w)
        sb = ttk.Scrollbar(right, orient="vertical", command=self.fl_tree.yview)
        self.fl_tree.configure(yscrollcommand=sb.set)
        self.fl_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self._refresh_fl_tree()

    def _refresh_fl_dropdowns(self):
        codes = sorted(self.fs.airports.keys())
        self.fl_from_cb["values"] = codes
        self.fl_to_cb["values"]   = codes

    def _add_flight(self):
        frm   = self.fl_from_var.get().upper()
        to    = self.fl_to_var.get().upper()
        price = self.fl_price.get()
        if not frm or not to or not price:
            messagebox.showwarning("Missing", "Fill in From, To, and Price.")
            return
        try:
            price = float(price)
        except ValueError:
            messagebox.showerror("Invalid", "Price must be a number.")
            return
        ok, msg = self.fs.add_flight(frm, to, price)
        if ok:
            self._refresh_fl_tree()
            self.fl_price.clear()
            self._status(f"Flight {frm}→{to} added.", C["accent2"])
        else:
            messagebox.showerror("Error", msg)

    def _remove_flight(self):
        sel = self.fl_tree.selection()
        if not sel:
            messagebox.showinfo("Select row", "Please select a flight row first.")
            return
        vals = self.fl_tree.item(sel[0])["values"]
        frm, to = vals[0], vals[1]
        self.fs.remove_flight(frm, to)
        self._refresh_fl_tree()
        self._status(f"Flight {frm}→{to} removed.", C["warn"])

    def _refresh_fl_tree(self):
        for row in self.fl_tree.get_children():
            self.fl_tree.delete(row)
        for frm, to, price in sorted(self.fs.get_all_flights()):
            self.fl_tree.insert("", "end", values=(
                frm, to, f"${price:,}", f"PKR {int(price*USD_TO_PKR):,}"
            ))

    # ═════════════════════════════════════════════════════════
    #   TAB 4 – World Map
    # ═════════════════════════════════════════════════════════
    def _build_map_tab(self):
        tab = self.tab_map

        info = tk.Frame(tab, bg=C["panel"], height=44)
        info.pack(fill="x")
        info.pack_propagate(False)
        tk.Label(info,
                 text="  Hover over dots for airport info  |  Gold lines = found route  |  Use Route Search to highlight a path",
                 bg=C["panel"], fg=C["subtext"], font=FONT_SMALL).pack(side="left", padx=12)

        self.map_canvas = MapCanvas(tab, self.fs)
        self.map_canvas.pack(fill="both", expand=True, padx=8, pady=8)

    # ── treeview helper ─────────────────────────────────────
    def _style_treeview(self, tree, cols):
        style = ttk.Style()
        style.configure("Treeview",
                        background=C["row_even"],
                        foreground=C["text"],
                        fieldbackground=C["row_even"],
                        rowheight=28,
                        font=FONT_MONO,
                        borderwidth=0)
        style.configure("Treeview.Heading",
                        background=C["panel"],
                        foreground=C["accent"],
                        font=FONT_HEAD,
                        relief="flat")
        style.map("Treeview",
                  background=[("selected", C["select"])],
                  foreground=[("selected", C["text"])])
        for col in cols:
            tree.heading(col, text=col)
        tree.tag_configure("odd", background=C["row_odd"])
        tree.bind("<<TreeviewSelect>>", lambda _: None)


# ─────────────────────────────────────────────────────────────
#   ENTRY POINT
# ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = FlightApp()
    app.mainloop()
