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

Pending: desktop and narrow viewport; search, no-results state, selection and reset; attribution; keyboard list interaction; missing map-library fallback. Do not mark the demo browser-verified until those checks have actually run.

On 10 December 2026 the automated browser could not reach the local HTTP preview (connection timeout). A direct file preview was then rejected by the browser's URL policy. No interactive or visual pass is claimed. The next step is to review the page in an accessible HTTP preview or manually in a local browser, then enable public hosting once the review passes. No browser/network security settings were changed.
