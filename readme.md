
# How Bad Are Syracuse Winters (Compared to NY State)?

Syracuse is known for brutal winters, but how much worse is it really than the rest
of New York? This project is a data pipeline that answers that with 11 winters of
daily weather (2015-16 to 2025-26) for Syracuse, Buffalo, Monticello, Montauk and
New York City. It pulls the data from the Open-Meteo API, keeps December to February,
converts snow and rain to inches, labels each winter, and summarises every city's
winters: total snow, snow days, days below freezing and average temperatures. The
results are saved as CSV files and shown in a Streamlit dashboard where Syracuse is
always on screen and you choose which cities to compare it with. It's aimed at
students (and their parents) trying to decide whether they're ready for a Syracuse
winter.
Syracuse is sterotypically known for its intense winter season, and as an upperclassman 
at Syracuse University I understand this very well. But is Syracuse's weather actually 
statistically more severe in the winter compared to other places in New York State? I 
created this data pipeline project to answer this with 11 winters of New York State 
weather, looking at Syracuse, Buffalo, Monticello, Montauk, and New York City. Using the
months of December to Feburary and an Open-Meteo API call, the results are converted from JSON to CSV and then 
## How to install and run

Open the repository in the IST356 dev container or GitHub Codespaces, open a
terminal and run:

```sh
cd /workspace
pip install -r requirements.txt
cd /workspace/code
python project.py
```

- `python project.py` downloads the data, saves the CSVs and then opens the dashboard.
- Open the dashboard on port **28502** (in Codespaces: PORTS tab, then the globe icon
  next to 28502). Stop it with Ctrl+C.

To open only the dashboard (after the data has been downloaded once):

```sh
cd /workspace/code
streamlit run dashboard.py --server.port 28502
```

Always run commands from the `code/` folder, because the data paths are relative to
it. If you get `ModuleNotFoundError`, a virtual environment is probably switched on:
run `deactivate` and try again. The first run calls the API; later runs reuse the
saved responses in `code/data/raw/`.

## Data sources

- **Open-Meteo Geocoding API**: `https://geocoding-api.open-meteo.com/v1/search`
  turns each city name into latitude and longitude.
- **Open-Meteo Historical Weather API**: `https://archive-api.open-meteo.com/v1/archive`
  gives daily high and low temperature, snowfall and precipitation.

Both are free and need no API key. Weather data by
[Open-Meteo.com](https://open-meteo.com/), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Files

| File | What it does |
|---|---|
| `code/extract.py` | Calls the two APIs (retrying if the server times out) and saves each response in `data/raw/` so it's only downloaded once |
| `code/tables.py` | Cleans and reshapes the data: JSON to DataFrame, unit conversion, winter labels, per-winter summaries, averages and a snow grid |
| `code/project.py` | Runs the pipeline for every city, saves the CSVs to `data/processed/`, then opens the dashboard |
| `code/dashboard.py` | Streamlit dashboard with Plotly and seaborn charts |
| `code/test_tables.py` | pytest tests for the functions in `tables.py` |

## How it works

1. **Extract** (`extract.py`): for each city, the geocoder finds its coordinates
   (checking it's the one in New York State, not Syracuse, Utah), then the archive
   API returns its daily weather. Every request uses `raise_for_status()`, and each
   response is cached as JSON.
2. **Transform** (`tables.py`): each city's JSON becomes a DataFrame. The cities are
   stacked with `concat`, repeated and missing days are dropped, and only December to
   February is kept. Each winter gets a label (December 2015 counts with
   January-February 2016 as "2015-16"), each day is classified with `apply`, and
   `groupby` with named aggregation summarises every city-winter.
3. **Load** (`project.py`): the summaries are joined to each city's location with
   `merge` and saved as CSV files.
4. **Visualise** (`dashboard.py`): the dashboard reads the CSVs (cached with
   `st.cache_data`) and shows a typical winter for each city, total snow each winter
   (Plotly line chart), average snow (Plotly bar chart), the spread of overnight lows
   (seaborn violin plot) and the full data (a `pivot` table plus a download button).

## Known limitations

- The weather comes from a model (reanalysis), not airport weather stations, so totals
  won't match official National Weather Service snowfall, and narrow lake-effect snow
  bands may be smoothed out.
- Each city is a single point (its centre), not the whole area around it.
- "Winter" means December to February only, so snow in November and March isn't
  counted.
- Paths are relative, so the scripts must be run from the `code/` folder.
- The tests cover `tables.py` only, not the API calls or the dashboard.

## AI use statement

I used Claude throughout this assignment in accordance with the course AI policy.

Planning: I used Claude to locate potential free APIs I could use for this project. 
Through a number of suggestions I decided in Open-Meteo and to make my project about
Syracuse and its winters, and how they compare to others in New York State. I also used 
Claude to suggest the proper modulation of my project.
Code: Claude was heavily involved in the first drafts of extract.py, tables.py, project.py, and tables.py.
I ran each step myself and used CLaude to suggest lines of code based  strictly in our source material to locate
familiar techniques, and swapped out unfamiliar techniques I couldn't explain.

The AI was wrong on numerous occasions:

- The dashboard's bar chart was initially color coded incorrectly, with Buffalo being Syracuse Orange for example. The first draft had zero colors at all. 
- I did not agree with the way Claude tried to modulate my project as I felt it wasn't faithful to how we structured things in our class material.
- Claude suggested code on occassions that I did not recognize or recognized as ineffiicient, so I told it to look thorugh class examples and use how we did it in class.

- Readme: drafted with Claude and edited by me, the AI Policy and abstract is fully human.
