# Sources, contribution and limits

## Original work, 2024

Henry Briscoe's UNIGIS Visualisation and Cartography assignment 4 selected St Andrews transport records, checked their positions in ArcGIS Pro, merged route information manually and adapted a supplied Leaflet framework. The report acknowledges ChatGPT assistance with filtering, cleaning and extraction of route information. The original source and report remain in the private coursework archive. References place the work in November 2024; the exact NaPTAN download day is not recorded here.

## This edition, December 2026

The portfolio edition is a new, small implementation of the original stop-map idea. AI assistance was used for the interface, recovery script, source comparison and documentation. It retains the submitted 121-stop selection and original coordinates. It adds search, keyboard-operable list controls, a responsive layout, HTTPS tiles, failure messages and explicit historical context. It does not imply these additions were part of the assessed 2024 submission.

All 121 selected records match the archived NaPTAN file for stop identifier, name, landmark, street, locality and coordinates. The submitted CSV and GeoJSON also match. The source CSV has 196 rows; the submitted selection is not a demonstrated exhaustive inventory of St Andrews. All selected records were marked active in that archive. That status is not a claim about today.

The pandas-exported source stores these numeric-looking NaPTAN codes with a trailing `.0`; the recovery script strips only that suffix and keeps identifiers as strings. No geographic coordinates are changed. See [the audit receipt](../data/audit.json).

## Data and third-party material

- Stop fields: Department for Transport, **NaPTAN**. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). [DfT's NaPTAN terms](https://beta-naptan.dft.gov.uk/terms-conditions) identify that licence; checked 9 December 2026.
- Original route-number strings came from a manual match to bustimes.org. They are **not included** in the published data model: the match has not been independently verified and the precise historical source chain has not been reconstructed. This is a stop-location demonstration.
- Leaflet 1.9.4 is loaded from a pinned CDN URL with integrity attributes. Its [BSD licence](https://github.com/Leaflet/Leaflet/blob/v1.9.4/LICENSE) applies to that library. Course framework code and the original bus icon are not redistributed here.
- Basemap: OpenStreetMap contributors, with visible attribution and a link to [copyright information](https://www.openstreetmap.org/copyright). Tiles are requested on demand over HTTPS under the [tile usage policy](https://operations.osmfoundation.org/policies/tiles/); no tile downloading or prefetching facility is provided. Browser caching and referrer headers are retained. The basemap is current, while the stop overlay is historical.

Map display requires access to the CDN and tile provider. The list still works if Leaflet is unavailable; the data download and explanatory text are available without the map. This is not a live service, current timetable, route planner or measured accessibility analysis.
