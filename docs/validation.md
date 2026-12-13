# Validation record

9 December 2026, portfolio preparation.

- Recovery script executed successfully against the private archive: 121 selected stops, 121 unique identifiers and 121 exact source matches for the inspected fields.
- Every submitted CSV coordinate matches the submitted GeoJSON and original NaPTAN extract.
- Stop-type counts: BCT 115, BCS 5, BCQ 1; all marked active in the archived source.
- Coordinates lie within the expected St Andrews extent. This is a plausibility check, not a positional-accuracy assessment.
- `node --check app.js` passed.
- Browser review results are recorded below as they are completed. A static syntax check is not a browser test.

## Reproduce the data check

Python 3.11 or later; standard library only:

```powershell
python scripts/prepare_data.py --archive "PATH/TO/Visualisation and Cartography"
```

The archive is private and not necessary to view the map. Logical source paths and SHA-256 hashes are in `data/audit.json`. The label `submission` stands for the single folder containing `Assignment 4/CleanedStAndrewsStops.csv`. Its actual name stays private. The script writes only its output folder and fails on duplicate IDs, ambiguous source matches, mismatched coordinates/attributes or unexpected archived stop status/type.

## Browser checks

The [hosted map](https://henryb-gis.github.io/st-andrews-bus-map/) was reviewed on 10 December 2026 in the ChatGPT in-app browser. The GitHub Pages build and deployment passed.

| Check | Observed result |
| --- | --- |
| Initial desktop view | Basemap, stop markers, 121-stop list and attribution visible |
| Search by name/street | Abbey Street returns three records: the named stop and two Byre Theatre stops on that street |
| Search by identifier | 34343567 returns one Abbey Street record |
| Keyboard selection | Enter on the list button opens the matching popup with stop ID and historical label |
| No results | An unmatched query shows zero results and a helpful message |
| Reset | Show all stops clears the search and restores the 121-record list and full map extent |
| Narrow layout | Map, controls and list stack readably; search and selection work; measured page and scroll widths both 416 CSS pixels |
| Runtime diagnostics | No errors or warnings captured during the reviewed interactions |

The narrow viewport was requested as 390 × 844; the embedded browser reported a 416 CSS-pixel page width. This is a responsive check, not a physical-device certification. Failure messages for unavailable Leaflet, tiles or stop data were inspected in code but were not deliberately triggered in the live browser. No screen-reader or exhaustive accessibility audit is claimed.

An earlier local preview was blocked by a connection timeout and the browser's file-URL policy. The hosted HTTPS review above resolves that preview blocker without changing browser/network security settings.

## Repeatable checks added on 12 December

The data loaded by the browser must match the GeoJSON download. The tests compare the two files, check the 121 identifiers and audit counts, restrict exported properties to the five approved fields and check longitude and latitude against the study extent. Synthetic import cases cover duplicated source records, changed coordinates, leading zeroes, exclusion of a route field and protection of the input folder.

These checks run in GitHub Actions alongside JavaScript syntax checks. The archived source files remain private. To repeat the historical comparison, the original inputs are still required.

## Browser regression checks

The [Chrome test](../tests/browser.cjs) uses the committed page and stop data. It supplies Leaflet 1.9.4 from the npm package and substitutes an empty tile for the external basemap. It checks keyboard search, mobile navigation back to the selected result, reset, no matches and failure of each of the three data or map resources. It makes no requests to the live tile service.

The searchable list provides keyboard access to every stop. Marker icons do not duplicate all 121 tab stops. The tests cover browser behaviour with simulated resource failures. Real service availability and screen-reader output need separate checks.

To repeat locally with Chrome and Node.js installed, run `npm install --no-save --no-package-lock --ignore-scripts playwright-core@1.55.1 leaflet@1.9.4`, then `node tests/browser.cjs`. The app itself still needs no build step.
