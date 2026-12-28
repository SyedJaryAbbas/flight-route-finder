# ✈ Flight Route Finder — DSA Project

A desktop application that finds the **cheapest flight route** between any two airports using **Dijkstra's algorithm**, built with custom data structures as part of a Data Structures & Algorithms (DSA) course project.

---

## 📸 Features

| Feature | Description |
|---|---|
| 🔍 **Route Search** | Find the cheapest path between any two airports with full cost breakdown |
| 🗺 **World Map** | Interactive canvas showing all airports and highlights the found route |
| 🏢 **Airport Manager** | Add or remove airports from the system at runtime |
| 🛫 **Flight Manager** | Add or remove individual flight routes with custom prices |
| 💱 **Dual Currency** | All prices shown in both USD and PKR (1 USD = 280 PKR) |

---

## 🧠 Data Structures Used

### Linked List — `FlightNode` + `FlightList`
Each airport maintains a **singly linked list** of its outgoing flights.  
- `FlightNode` holds the destination airport code, price, and a `next` pointer.  
- `FlightList` provides `add_flight()` (O(1) prepend) and `all_flights()` (generator traversal).

### Graph (Adjacency List)
The overall flight network is stored as a **dictionary of linked lists** — a classic adjacency list representation.  
- Key: airport IATA code  
- Value: `FlightList` of outgoing edges

### Priority Queue (Min-Heap) — `heapq`
Dijkstra's algorithm uses Python's built-in `heapq` module as a **min-priority queue** to always expand the cheapest unexplored node first.

---

## 🔬 Algorithm — Dijkstra's Shortest Path

```
1. Set cost[start] = 0, cost[all others] = ∞
2. Push (0, start) into min-heap
3. While heap not empty:
   a. Pop cheapest (cost, city)
   b. If cost > known best → skip (stale entry)
   c. For each neighbor via linked list:
      - new_cost = cost + flight_price
      - If new_cost < cost[neighbor]: update, push to heap
4. Reconstruct path by back-tracking came_from[]
```

**Time Complexity:** O((V + E) log V)  
**Space Complexity:** O(V + E)

---

## 🗂 Project Structure

```
Project.py          ← All-in-one file: data structures + algorithm + GUI
README.md           ← This file
requirements.txt    ← Dependencies (only stdlib)
.gitignore          ← Python gitignore
```

---

## 🚀 How to Run

### Requirements
- Python 3.8 or later
- `tkinter` (included in standard Python — no extra install needed on Windows/macOS)

> On Ubuntu/Debian Linux, install tkinter with:
> ```bash
> sudo apt-get install python3-tk
> ```

### Run
```bash
python Project.py
```

---

## 🖥 GUI Overview

### Tab 1 — Route Search
1. Type the **FROM** airport code (e.g. `KHI`)
2. Type the **TO** airport code (e.g. `LHR`)
3. Click **SEARCH ROUTE**
4. View the cheapest route, total cost in USD and PKR, and a per-leg breakdown

### Tab 2 — Airports
- View all airports grouped with their country and city name
- Add new airports by entering a code, country, and name
- Remove airports (also removes all their associated flights)

### Tab 3 — Flights
- Browse all available flight routes and their prices
- Add new one-way flights between any two airports
- Remove existing flight routes

### Tab 4 — World Map
- Visual canvas showing all 24 airports plotted on a world map
- After a route search, the found path is highlighted in **gold**
- Hover over any dot to see the airport name and country

---

## 🌍 Pre-loaded Airports (24 airports)

| Region | Airports |
|---|---|
| Pakistan | KHI, LHE, ISB |
| UAE / Gulf | DXB, AUH, DOH, RUH, JED |
| Europe | LHR, CDG, FRA, IST |
| Asia | BKK, KUL, SIN, PEK |
| USA | JFK, ORD, LAX |
| India | MUM, DEL |
| Other | SYD, NBO, CAI |

---

## 👤 Author

**Syed Jary Abbas**  
DSA Course Project  
Habib University, Computer Science  
2026

---

## 📄 License

This project is submitted as a university course assignment.
