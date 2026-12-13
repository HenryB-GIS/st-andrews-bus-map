# St Andrews bus stops: from public data to an interactive map

I prepared a selection of St Andrews bus-stop records, checked their locations and turned them into a Leaflet webmap for my UNIGIS cartography coursework. This portfolio edition makes the historical selection easier to explore and documents the checks behind it.

**121 archived stops · searchable map · original work from 2024.** This is a historical demonstration, not current travel information. The portfolio edition was prepared in December 2026 with AI assistance.

**[Explore the live map →](https://henryb-gis.github.io/st-andrews-bus-map/)**

Published and browser-checked on 10 December 2026. Search, stop selection, keyboard activation, reset and the narrow layout were checked on the hosted edition. [Validation details](docs/validation.md).

## Explore it

Use the live map above, or download the repository and, from its folder, run:

```console
python -m http.server 8000 --bind 127.0.0.1
```

Open **http://localhost:8000**. Search a stop name, street or identifier; select a result to inspect its location. The stop list and GeoJSON download also provide access to the data. The map uses Leaflet 1.9.4 and OpenStreetMap tiles, so displaying it requires internet access.

## What this demonstrates

- Preparing public transport data for a small web application.
- Checking identifiers, coordinates and attributes against an archived source.
- Explaining the distinction between historical data and current services.
- Presenting a map with a searchable list, keyboard controls and fallback messages.

The audit matched **all 121 selected records** to the archived NaPTAN extract. Their names and coordinates also match the submitted CSV and GeoJSON. There are no duplicate identifiers. This verifies consistency with that source; it does not establish that the selection contains every stop in town or that the locations are current.

## Why use stop identifiers?

The 121 stops have just **73 distinct common names**. Searching for Abbey Street finds one stop with that name and two different Byre Theatre stops on that street. A join on the name alone could confuse the two Byre Theatre records. The preparation script matches the archived identifier and checks the location and labels separately.

Run `python -m unittest discover -s tests -v` with Python 3.11 or later. [The tests](tests/test_snapshot.py) check the published files and exercise the preparation script on invented inputs. No private coursework is needed.

## Original work and later revision

In 2024 I selected and cleaned the records, checked positions in ArcGIS Pro, manually matched route information and adapted a supplied Leaflet framework. My report acknowledges AI assistance with the data-preparation scripts.

The 2026 edition adds a new interface, search, source checks and clearer context with AI assistance. It retains the original stop locations. The manually joined route numbers are omitted because their matches have not been independently verified. These changes are not presented as original assessed code.

[Sources and contribution](docs/provenance.md) · [Validation and recovery instructions](docs/validation.md) · [Audit receipt](data/audit.json) · [GeoJSON](data/stops.geojson)

Stop data: Department for Transport, NaPTAN. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Basemap: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The repository does not redistribute course materials or the original icon.

[Portfolio](https://henryb-gis.github.io/) · [GitHub profile](https://github.com/HenryB-GIS)
