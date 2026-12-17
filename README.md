# Empty Container Matcher

A daily Python + SQL job that matches containers that just became empty with vendors who need a container nearby, and emails each vendor an update.

> Personal demo project. It is inspired by process automation I worked on as a working student in container logistics. All data here is made up, and the code was written from scratch for this repository.

## The problem

After an import delivery, a container is unloaded at the customer and usually goes back **empty** to the depot. At the same time, an exporter in the same area may need an empty container, which is then taken **out of** the depot again. That is two empty truck moves that nobody pays for.

If the empty container goes straight to the exporter instead, both empty moves are avoided. On top of that, vendors used to ask by email every day which containers were free, and someone had to check and answer by hand.

## What the script does

1. Loads containers, vendors and open requests from CSV files into SQLite
2. Finds all containers that fit a request: same city, same container type, empty inside the request's time window ([`sql/candidates.sql`](sql/candidates.sql))
3. Gives each request the earliest fitting container, and each container to only one request
4. Writes an Excel report with three sheets: matches, open requests, free empties
5. Writes one email per vendor with their reserved containers and the other empties coming up in their city (sent via SMTP with `--send`)
6. Prints how many empty moves were avoided

Example run on the sample data:

```
Run date:            2026-12-15
Open requests:       25
Matched:             16
Empty moves avoided: 32 (about EUR 4,800)
```

The EUR figure uses an assumed EUR 150 per empty move (`COST_PER_EMPTY_MOVE` in `matcher.py`).

## How to run

```
pip install -r requirements.txt
python src/generate_sample_data.py      # creates made-up data in data/
python src/matcher.py --date 2026-12-15
```

Output goes to `output/<date>/`: `container_report.xlsx` and `emails/<vendor>.eml` (open them in Outlook or any mail program).

To really send the emails, set `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` and `SMTP_FROM` as environment variables and add `--send`.

To run it every morning, schedule `python src/matcher.py --send` with cron (Linux/macOS) or the Windows Task Scheduler.

## Files

| Path | Purpose |
| --- | --- |
| `data/*.csv` | Sample containers, vendors and requests |
| `sql/schema.sql` | Tables |
| `sql/candidates.sql` | The matching query (JOIN on city, type and date window) |
| `src/matcher.py` | The daily job |
| `src/generate_sample_data.py` | Creates the sample data |

## Ideas for next steps

- Match on distance between cities instead of the same city only
- Let vendors book a container with one click instead of replying by email
- Show matches and savings in a Power BI dashboard
