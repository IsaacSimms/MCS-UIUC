# Running GeoSearch-IR

Quick reference for setting up a terminal and running the CLI and web UI versions of **GeoSearch-IR**.

---

## 1. Terminal Setup

1. Open a terminal and move to the repository root:

   ```bash
   cd "/Users/isaacsimms/Desktop/repos/MCS-UIUC/Text Information Systems - CS410/Programming/GeoSearch-IR-CS410"
   ```

2. Activate your Python 3.12 virtual environment (`venv`) if `(venv )` is not already shown in your prompt:

   ```bash
   source <path-to-your-venv>/bin/activate
   ```

   If you ever need to recreate the virtual environment from scratch with Homebrew Python 3.12:

   ```bash
   /opt/homebrew/bin/python3.12 -m venv venv
   source venv/bin/activate
   python -m pip install 'pyserini==1.2.0' pandas rtree geopy flask simplekml
   ```

3. Verify Python and Java 21 (required by Pyserini/Lucene):

   ```bash
   python --version
   java -version
   ```

   If `java -version` is missing or not Java 21, export `JAVA_HOME`:

   ```bash
   export JAVA_HOME=$(/usr/libexec/java_home -v 21)
   ```

4. **Lucene index (only if missing or rebuilding):**  
   The prebuilt index lives at `geosearch_work/index`. To build or rebuild it:

   ```bash
   python -m src.text.bm25_search --build-only
   # or force a rebuild after changing data/restaurants.jsonl:
   python -m src.text.bm25_search --build-only --rebuild
   ```

---

## 2. Running the CLI Versions

### Hybrid Search CLI

Runs spatial filtering (R-tree + great-circle radius) -> Lucene BM25 -> distance-decay reranking:

```bash
python -m src.scripts.run_hybrid_query --query 'pizza' --latitude 36.12 --longitude -115.17 --profile moderate --top-k 5 --candidate-limit 20
```

Key flags:
- `--profile`: `lazy` (10 mi, 0.25 BM25 / 0.75 spatial), `moderate` (20 mi, 0.50 / 0.50), `foodie` (25 mi, 0.75 / 0.25)
- `--radius-miles`, `--bm25-weight`, `--spatial-weight`: override profile defaults manually
- `--top-k`: number of hybrid results returned (default `2`)
- `--candidate-limit`: number of radius-filtered BM25 candidates entering reranking (default `20`)
- `--json`: emit a single JSON object containing `bm25_ranking` and `hybrid_ranking`

Example with explicit query in Phoenix:

```bash
python -m src.scripts.run_hybrid_query --query 'italian delivery' --latitude 33.45 --longitude -112.07 --profile foodie --top-k 10
```

### Interactive Text-Only BM25 CLI

Queries the Lucene index directly without spatial filtering or distance decay:

```bash
python -m src.text.bm25_search
```

---

## 3. Running the UI Version (Flask Web App)

Start the server:

```bash
python -m src.webapp.app
```

Open `http://127.0.0.1:5000` in your browser. Press `Ctrl+C` in the terminal to stop it.

- If port `5000` is busy (e.g., macOS AirPlay Receiver), use port `5001`:

  ```bash
  python -m flask --app src.webapp.app run --port 5001
  ```

  Then open `http://127.0.0.1:5001`.

- Do a hard refresh (`Cmd+Shift+R`) if the page was previously open before code updates.
- The first search takes a few seconds to initialize Pyserini and build the in-memory R-tree; subsequent searches reuse them.

### Testing in the UI

1. Wait for the top-right status bar to finish loading all 13,144 restaurant dots.
2. Click inside a restaurant cluster on the map (or type coordinates from the table below).  
   *Note: **My Location** will return 0 results if you are outside the covered metro areas.*
3. Enter a query, choose a **Profile** (`Lazy`, `Moderate`, or `Foodie`), and click **Search**.
4. Switch between **Hybrid Ranking** and **BM25 Only** tabs to compare reranking against raw text order.
5. Click any sidebar card or map dot to inspect scores, distance, rating, and expandable **Venue amenities**.
6. Use **Saved States** to save and reload searches in `localStorage`.

### Sample Coordinates & Queries (Covered Cities)

| City | Latitude | Longitude | Sample Query |
| --- | ---: | ---: | --- |
| Las Vegas | `36.12` | `-115.17` | `mexican food with outdoor seating` |
| Toronto | `43.65` | `-79.38` | `italian dinner with reservations` |
| Phoenix | `33.45` | `-112.07` | `thai takeout` |
| Charlotte | `35.23` | `-80.84` | `kid friendly italian restaurant` |
| Pittsburgh | `40.44` | `-80.00` | `chinese delivery` |

---

## 4. Tests & Evaluation (Optional)

Run unit and integration tests:

```bash
python -m unittest discover -s tests -v
```

Re-run the 25-topic, 3-profile evaluation benchmark:

```bash
python -m evaluation.run_profiles
```
