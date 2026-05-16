# Telemetry Data Format

## Overview

AIApexIQ accepts telemetry data in CSV format. This document describes the required and optional fields, data types, validation rules, and best practices for preparing telemetry files.

## File Format

- **Format:** CSV (Comma-Separated Values)
- **Encoding:** UTF-8
- **Line Endings:** Any (CRLF, LF, or CR)
- **Header Row:** Required (first row must contain field names)
- **File Extension:** `.csv`

## Required Fields

All telemetry CSV files must include the following fields:

| Field Name | Data Type | Unit | Description | Example |
|------------|-----------|------|-------------|---------|
| `session_id` | string | - | Unique identifier for the session | `"practice_001"` |
| `lap_number` | integer | - | Current lap number (1-based) | `1` |
| `timestamp_ms` | integer | milliseconds | Timestamp since session start | `1000` |
| `distance_m` | float | meters | Distance traveled around the lap | `523.45` |
| `speed_kmh` | float | km/h | Vehicle speed | `145.8` |
| `throttle_pct` | float | percent | Throttle position (0-100) | `85.5` |
| `brake_pct` | float | percent | Brake pressure (0-100) | `0.0` |
| `steering_deg` | float | degrees | Steering angle (-180 to 180) | `15.2` |
| `gear` | integer | - | Current gear number | `4` |
| `rpm` | integer | RPM | Engine revolutions per minute | `7500` |
| `fuel_liters` | float | liters | Remaining fuel in tank | `45.3` |

## Optional Fields

These fields enhance analysis but are not required:

| Field Name | Data Type | Unit | Description | Example |
|------------|-----------|------|-------------|---------|
| `latitude` | float | degrees | GPS latitude coordinate | `40.7128` |
| `longitude` | float | degrees | GPS longitude coordinate | `-74.0060` |

## Field Specifications

### session_id
- **Type:** String
- **Constraints:** Must be consistent across all rows in a single file
- **Purpose:** Groups telemetry samples into a session
- **Best Practice:** Use descriptive identifiers like `"practice_2024-03-15_001"`

### lap_number
- **Type:** Integer
- **Constraints:** Must be ≥ 1
- **Purpose:** Groups samples into laps for comparison
- **Best Practice:** Start from 1 and increment sequentially

### timestamp_ms
- **Type:** Integer
- **Constraints:** Must be monotonically increasing within each lap
- **Purpose:** Establishes temporal order of samples
- **Best Practice:** Use milliseconds since session start (0-based)

### distance_m
- **Type:** Float
- **Constraints:** Should increase throughout the lap, typically 0 to track length
- **Purpose:** Enables spatial comparison between laps
- **Best Practice:** Reset to 0 at the start of each lap or use cumulative distance

### speed_kmh
- **Type:** Float
- **Constraints:** Should be ≥ 0
- **Unit:** Kilometers per hour
- **Purpose:** Analyzes speed profiles and corner speeds
- **Best Practice:** Record at consistent intervals (e.g., 10-100 Hz)

### throttle_pct
- **Type:** Float
- **Constraints:** 0.0 to 100.0
- **Unit:** Percentage
- **Purpose:** Detects delayed throttle application
- **Best Practice:** 0 = no throttle, 100 = full throttle

### brake_pct
- **Type:** Float
- **Constraints:** 0.0 to 100.0
- **Unit:** Percentage
- **Purpose:** Detects early or heavy braking
- **Best Practice:** 0 = no brake, 100 = maximum brake pressure

### steering_deg
- **Type:** Float
- **Constraints:** Typically -180.0 to 180.0
- **Unit:** Degrees
- **Purpose:** Identifies cornering sections
- **Best Practice:** Negative = left, Positive = right, 0 = straight

### gear
- **Type:** Integer
- **Constraints:** Typically 0 to 8
- **Purpose:** Analyzes gear selection and shift points
- **Best Practice:** 0 = neutral, 1-8 = forward gears

### rpm
- **Type:** Integer
- **Constraints:** Should be ≥ 0
- **Unit:** Revolutions per minute
- **Purpose:** Analyzes engine performance and shift timing
- **Best Practice:** Record actual engine RPM

### fuel_liters
- **Type:** Float
- **Constraints:** Should decrease over time
- **Unit:** Liters
- **Purpose:** Calculates fuel consumption and strategy
- **Best Practice:** Record remaining fuel, not consumed fuel

### latitude / longitude
- **Type:** Float
- **Constraints:** Valid GPS coordinates
- **Unit:** Degrees
- **Purpose:** Enables track mapping and GPS-based analysis
- **Best Practice:** Use decimal degrees format (e.g., 40.7128, -74.0060)

## Sample CSV Structure

```csv
session_id,lap_number,timestamp_ms,distance_m,speed_kmh,throttle_pct,brake_pct,steering_deg,gear,rpm,fuel_liters,latitude,longitude
practice_001,1,1000,0.0,85.5,45.2,0.0,0.0,2,4500,50.0,40.7128,-74.0060
practice_001,1,1100,12.5,92.3,58.7,0.0,2.5,3,5200,49.98,40.7129,-74.0061
practice_001,1,1200,28.4,105.8,75.3,0.0,5.8,3,6100,49.96,40.7130,-74.0062
practice_001,1,1300,48.2,125.4,85.0,0.0,8.2,4,6800,49.94,40.7131,-74.0063
practice_001,1,1400,72.8,142.6,92.5,0.0,12.5,4,7200,49.92,40.7132,-74.0064
```

## Validation Rules

The API validates telemetry files according to these rules:

### File-Level Validation
1. File must not be empty
2. File must contain a header row
3. Header row must include all required fields
4. File must contain at least one data row

### Session-Level Validation
1. All rows must have the same `session_id`
2. Session must contain at least one complete lap
3. Each lap must have at least two telemetry samples

### Row-Level Validation
1. All required fields must be present
2. Numeric fields must contain valid numbers
3. `timestamp_ms` must be monotonically increasing within each lap
4. Field values must be within reasonable ranges

### Lap-Level Validation
1. Each lap must have at least two samples
2. Lap duration must be > 0 seconds
3. Fuel consumption must be ≥ 0 liters per lap

## Data Collection Best Practices

### Sampling Rate
- **Minimum:** 1 Hz (1 sample per second)
- **Recommended:** 10-20 Hz for accurate analysis
- **Maximum:** 100 Hz (higher rates increase file size without significant benefit)

### Lap Detection
- Ensure lap numbers increment correctly
- Start each lap at a consistent track position
- Include complete laps only (avoid partial laps at session start/end)

### Fuel Data
- Record fuel at consistent intervals
- Ensure fuel decreases monotonically (no refueling mid-lap)
- Include at least 3 laps for accurate fuel consumption calculation

### Distance Tracking
- Use consistent distance measurement method
- Reset distance at lap start or use cumulative distance
- Ensure distance increases throughout the lap

### Data Quality
- Remove outliers and invalid samples before upload
- Ensure timestamps are accurate and consistent
- Verify all sensors are functioning correctly

## Common Issues and Solutions

### Issue: "Missing required fields"
**Cause:** CSV header is missing one or more required fields  
**Solution:** Ensure all required fields are present in the header row

### Issue: "Invalid telemetry value on row X"
**Cause:** Non-numeric value in a numeric field  
**Solution:** Check row X for invalid characters or empty values

### Issue: "Multiple session_id values"
**Cause:** Different session IDs in the same file  
**Solution:** Split data into separate files, one per session

### Issue: "Each lap must contain at least two samples"
**Cause:** Lap has only one telemetry sample  
**Solution:** Increase sampling rate or remove incomplete laps

### Issue: "Cannot calculate fuel strategy"
**Cause:** No fuel consumption detected (fuel_liters unchanged)  
**Solution:** Verify fuel sensor is working and recording changes

## Example Files

### Minimal Valid CSV
```csv
session_id,lap_number,timestamp_ms,distance_m,speed_kmh,throttle_pct,brake_pct,steering_deg,gear,rpm,fuel_liters
test_001,1,1000,0.0,100.0,80.0,0.0,0.0,4,7000,50.0
test_001,1,61000,1000.0,100.0,80.0,0.0,0.0,4,7000,48.0
```

### Complete CSV with GPS
```csv
session_id,lap_number,timestamp_ms,distance_m,speed_kmh,throttle_pct,brake_pct,steering_deg,gear,rpm,fuel_liters,latitude,longitude
race_001,1,1000,0.0,85.5,45.2,0.0,0.0,2,4500,50.0,40.7128,-74.0060
race_001,1,1100,12.5,92.3,58.7,0.0,2.5,3,5200,49.98,40.7129,-74.0061
race_001,1,61000,1000.0,85.5,45.2,0.0,0.0,2,4500,48.0,40.7128,-74.0060
race_001,2,61100,12.5,92.3,58.7,0.0,2.5,3,5200,47.98,40.7129,-74.0061
race_001,2,121000,1000.0,85.5,45.2,0.0,0.0,2,4500,46.0,40.7128,-74.0060
```

## Data Sources

AIApexIQ can work with telemetry from various sources:

### Sim Racing Platforms
- iRacing (export via telemetry tools)
- Assetto Corsa / Assetto Corsa Competizione
- rFactor 2
- F1 series games

### Real-World Data Loggers
- AiM Sports data loggers
- MoTeC systems
- RaceCapture
- Harry's LapTimer
- TrackAddict

### Export Format
Most data loggers can export to CSV. Ensure the export includes all required fields and follows the format specified in this document.

## Advanced Topics

### High-Frequency Data
For data sampled at >100 Hz, consider downsampling to 20-50 Hz to reduce file size while maintaining analysis quality.

### Multi-Session Analysis
To analyze multiple sessions, upload them separately. Each file should contain one session_id.

### Track Mapping
Include `latitude` and `longitude` fields for GPS-based track visualization and corner detection.

### Custom Fields
Additional fields beyond the required and optional fields are ignored by the API but can be included in the CSV for reference.

## File Size Considerations

- **Typical lap:** 60 seconds at 20 Hz = 1,200 samples
- **10-lap session:** ~12,000 rows
- **Estimated file size:** 1-2 MB per 10 laps (uncompressed CSV)
- **Maximum recommended:** 100,000 rows per file

For larger sessions, consider splitting into multiple files or reducing sampling rate.

## Version History

- **v1.0** (2024) - Initial telemetry format specification
- Supports CSV format with required and optional fields
- Validates data structure and content
- Compatible with AIApexIQ API v0.1.0

## Support

For questions about telemetry format or data preparation, refer to the main project documentation or API documentation.
