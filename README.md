# Lost & Found — Intelligent Item Matching System

A college mini-project built with **Python** and **Streamlit**. Students can report
lost and found items, browse and search all reports, and see automatically scored
**possible matches** between lost and found reports. Everything is stored
permanently in a plain text file (`items.txt`) — no database, no paid API.

> **Important:** the matching score is a rule-based similarity calculation.
> It is **not** machine learning or AI, and a match is **not proof of ownership**.
> Every match must be verified manually by comparing details and talking to the
> people involved.

---

## 1. Installation and running

You need Python 3.9 or newer installed on your computer
(download it from https://www.python.org/downloads/ — on Windows,
tick "Add Python to PATH" during installation).

### Option A — VS Code (recommended)

1. Install the **Python extension** in VS Code (by Microsoft).
2. Open the downloaded project folder in VS Code (**File → Open Folder**).
3. Open a terminal inside VS Code (**Terminal → New Terminal**), then:

```bash
# create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# install the only dependency
pip install -r requirements.txt
```

4. Press **F5** (a "Run Lost & Found (Streamlit)" launch configuration is
   included in `.vscode/launch.json`), or run in the terminal:

```bash
streamlit run app.py
```

### Option B — any terminal

```bash
# 1. (optional) create a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. install the only dependency
pip install -r requirements.txt

# 3. run the app
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.
The storage file `items.txt` is created automatically on first use.

> **Note:** this project cannot run in Bolt's preview panel — Bolt only runs
> JavaScript-based applications, while this project is Python + Streamlit on
> purpose (a project requirement). Run it locally with the steps above.

### Running the tests

```bash
python3 test_system.py   # 47 backend tests (classes, storage, matching)
python3 test_ui.py       # 26 interface tests (forms, search, delete, pages)
```

---

## 2. File overview

| File | Purpose |
|---|---|
| `app.py` | Streamlit user interface (5 pages) |
| `item_models.py` | `Item` parent class + `LostItem` / `FoundItem` child classes |
| `storage.py` | `StorageManager` class — reads/writes `items.txt` |
| `matching.py` | `MatchingSystem` class — calculates similarity scores |
| `exceptions.py` | Custom exceptions (`InvalidItemError`, `ItemNotFoundError`, `StorageError`) |
| `items.txt` | Permanent storage — one JSON record per line (auto-created) |
| `test_system.py` | Backend test suite |
| `test_ui.py` | Interface test suite (Streamlit AppTest) |
| `requirements.txt` | Python packages needed (`streamlit`) |

---

## 3. Features

- **Dashboard** — total lost items, total found items, possible matches, total reports, and navigation buttons.
- **Report a Lost Item** — validated form: name, category, description, lost location, lost date, optional reporter name.
- **Report a Found Item** — same form plus "where is the item now?" (e.g. security office).
- **View All Reports** — search by item name or location, filter lost/found/all, full details, delete with confirmation.
- **Possible Matches** — every lost report compared with every found report, scored out of 100, sorted highest first, with a full score breakdown.

---

## 4. The matching score

| Component | Weight | How it is calculated |
|---|---|---|
| Item name similarity | 40% | Word-overlap (Jaccard) between the two names, boosted to 85% if one name contains the other |
| Category | 20% | 20 points if both reports chose the same category, otherwise 0 |
| Description similarity | 20% | Word-overlap (Jaccard) between the two descriptions |
| Location similarity | 10% | Word-overlap between the two locations |
| Date closeness | 10% | 10 points if same day, decreasing daily, 0 when 7+ days apart |

Pairs scoring **45/100 or higher** are shown as possible matches.
Example: a lost report scoring `34 + 20 + 13.3 + 3.3 + 10 = 80.6 / 100`.

---

## 5. Where each mandatory Python concept is implemented

| # | Concept | Where | What to show your lecturer |
|---|---|---|---|
| 1 | **OOP / classes** | `item_models.py` → `class Item:` | Parent class holding name, category, description, location, date |
| 2 | **Inheritance** | `item_models.py` → `class LostItem(Item)`, `class FoundItem(Item)` | Children add owner/finder fields and inherit everything else |
| 3 | **Constructor** | `Item.__init__`, `LostItem.__init__`, `FoundItem.__init__`, `StorageManager.__init__`, `MatchingSystem` uses class attributes | `__init__()` initialises every object |
| 4 | **Encapsulation** | `item_models.py` — protected attributes (`self._name`) with `@property` getters and setters that validate | `item_id` cannot be edited from outside; every setter runs validation |
| 5 | **Polymorphism** | `item_models.py` — `display_details()` is overridden in `LostItem` and `FoundItem` | Same method call prints "LOST REPORT" or "FOUND REPORT" depending on the object |
| 6 | **Collections** | `CATEGORIES` is a **tuple** (fixed list); `to_dict()`/`breakdown` are **dictionaries**; `get_all()`/`find_matches()` return **lists**; sets inside `_tokenise()` | Each collection type used where it fits best |
| 7 | **File handling** | `storage.py` — `save()`, `get_all()`, `_rewrite()` open and parse `items.txt` | One JSON record per line; appended on save, rewritten on delete |
| 8 | **Exception handling** | `item_models.py`, `storage.py`, `matching.py`, `app.py` — `try / except / else / finally` | Example: `app.py` form submit uses all four blocks |
| 9 | **Custom exceptions** | `exceptions.py` — `InvalidItemError`, `ItemNotFoundError`, `StorageError` | All inherit from a common `LostItemSystemError` parent |
| 10 | **MatchingSystem class** | `matching.py` — `class MatchingSystem` with `score_pair()` and `find_matches()` | All matching maths lives in one separate class |

---

## 6. Input validation and error handling

| Situation | What happens |
|---|---|
| Empty form field | `InvalidItemError` → red message naming the missing field |
| Invalid date (wrong format / in the future) | `InvalidItemError` → friendly message, date picker prevents most cases |
| Category not from the list | `InvalidItemError` |
| `items.txt` missing | Created automatically on first use |
| `items.txt` unreadable / no permission | `StorageError` → message explaining the storage problem |
| Corrupted line in `items.txt` | Skipped with a warning; "repair" removes bad lines |
| Deleting a nonexistent item | `ItemNotFoundError` → "This report was already deleted." |
| Field too long | `InvalidItemError` with the character limit |

---

## 7. Sample test cases and outputs

All from `python3 test_system.py` (47/47 passing):

```
TEST 1: Add a lost item and a found item
  PASS  Lost item saved with id            -> id like L-20261219-001
  PASS  Found item saved with id           -> id like F-20261219-001
  PASS  Polymorphism: display_details differs

TEST 2: Validation errors
  PASS  Empty name raises InvalidItemError
  PASS  Future date raises InvalidItemError
  PASS  Nothing saved when validation fails

TEST 3: Matching
  PASS  Best match is the bottle pair
  INFO  best match score = 80.6/100
        Item name (40%): 34.0/40.0 (words in common: 85%)
        Category (20%): 20.0/20.0 (same category)
        Description (20%): 13.3/20.0 (words in common: 67%)
        Location (10%): 3.3/10.0 (words in common: 33%)
        Date (10%): 10.0/10.0 (same day)
  PASS  Identical records score 100
  PASS  Textbook and umbrella should NOT match

TEST 5: Deleting reports
  PASS  Existing report deleted
  PASS  Deleting nonexistent id raises ItemNotFoundError

TEST 7: Persistence
  PASS  Same records after restart          <- items.txt is read again
  PASS  Matches still computed after restart
```

Manual restart test: add reports in the app, close it (Ctrl+C), run
`streamlit run app.py` again — every report is still there because it lives in
`items.txt`.

---

## 8. Demo script for your presentation

1. Open the **Dashboard** — show the four counters.
2. Report a **lost item** (e.g. "Blue backpack", Bags & Wallets, yesterday).
3. Report a **found item** with similar words — show the success message.
4. Open **Possible Matches** — show the score and expand the breakdown.
5. In **All Reports**, search "backpack", then delete one report with confirmation.
6. Restart the app and show that the remaining report is still there.
