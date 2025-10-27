# Usage Example for Enhanced filter_home_eval_with_phone_locations.py

## Basic Usage (without GeoJSON generation)
```bash
python manage.py filter_home_eval_with_phone_locations 2025-09-01 --exclude-country "Mexico" --limit 10
```

## Usage with GeoJSON Generation
```bash
python manage.py filter_home_eval_with_phone_locations 2025-09-01 --exclude-country "Mexico" --limit 10 --generate-geojson --output-dir "geojson_output"
```

## All Available Options
```bash
python manage.py filter_home_eval_with_phone_locations 2025-09-01 \
    --exclude-country "Mexico" \
    --limit 100 \
    --show-details \
    --batch-size 1000 \
    --use-raw-sql \
    --generate-geojson \
    --output-dir "output"
```

## What the Enhanced Script Does

1. **Filters HomeEval records** by date and excludes specified country
2. **Finds PhoneLocation matches** for each HomeEval ad_id
3. **Prints summary statistics** including:
   - AD ID and phone location counts
   - Country breakdown
   - Total statistics

4. **Generates GeoJSON files** (when --generate-geojson is used):
   - One file per HomeEval that has PhoneLocation data
   - Filename format: `{ad_id}-{date}.geojson`
   - Each file contains all PhoneLocation points for that HomeEval
   - Properties include both HomeEval country info and PhoneLocation details

## GeoJSON File Structure

Each generated GeoJSON file contains:
- **FeatureCollection** with Point geometries
- **Properties** for each PhoneLocation:
  - `country`: From HomeEval (full country name)
  - `iso_country_code`: From HomeEval (2-letter ISO code)
  - `phone_location_country`: From PhoneLocation (2-letter code)
  - All other PhoneLocation fields (device_id, timestamp, coordinates, etc.)

## Output Directory
- Default: `output/`
- Customizable with `--output-dir` parameter
- Directory is created automatically if it doesn't exist
