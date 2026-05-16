# AIApexIQ API Documentation

## Overview

The AIApexIQ API provides endpoints for analyzing motorsport telemetry data, generating driving insights, and calculating fuel strategy recommendations.

**Base URL:** `http://127.0.0.1:8000`

**API Version:** 0.1.0

## Authentication

The current version does not require authentication. All endpoints are publicly accessible.

## Endpoints

### Health Check

Check if the API is running and responsive.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "ok"
}
```

**Status Codes:**
- `200 OK` - API is healthy and running

**Example:**
```bash
curl http://127.0.0.1:8000/health
```

---

### Dashboard

Serve the web dashboard interface.

**Endpoint:** `GET /`

**Response:** HTML page

**Status Codes:**
- `200 OK` - Dashboard page returned

**Example:**
```bash
curl http://127.0.0.1:8000/
```

---

### Analyze Telemetry

Upload and analyze a telemetry CSV file to generate lap analysis, driving insights, and fuel strategy.

**Endpoint:** `POST /analyze`

**Content-Type:** `multipart/form-data`

**Query Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `target_race_laps` | integer | No | 20 | Target race distance in laps (must be ≥ 1) |
| `safety_margin_liters` | float | No | 1.5 | Fuel safety margin in liters (must be ≥ 0) |

**Request Body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | file | Yes | CSV file containing telemetry data |

**CSV File Requirements:**

The uploaded CSV must contain the following columns:
- `session_id` - Unique session identifier
- `lap_number` - Current lap number
- `timestamp_ms` - Timestamp in milliseconds
- `distance_m` - Distance around the lap in meters
- `speed_kmh` - Vehicle speed in km/h
- `throttle_pct` - Throttle percentage (0-100)
- `brake_pct` - Brake pressure percentage (0-100)
- `steering_deg` - Steering angle in degrees
- `gear` - Current gear number
- `rpm` - Engine RPM
- `fuel_liters` - Remaining fuel in liters

Optional columns:
- `latitude` - GPS latitude
- `longitude` - GPS longitude

**Response:**

```json
{
  "session": {
    "session_id": "string",
    "total_laps": 0,
    "fastest_lap_number": 0,
    "fastest_lap_seconds": 0.0,
    "laps": [
      {
        "lap_number": 0,
        "start_timestamp_ms": 0,
        "end_timestamp_ms": 0,
        "duration_seconds": 0.0,
        "average_speed_kmh": 0.0,
        "min_speed_kmh": 0.0,
        "max_speed_kmh": 0.0,
        "fuel_start_liters": 0.0,
        "fuel_end_liters": 0.0,
        "fuel_used_liters": 0.0,
        "sample_count": 0
      }
    ]
  },
  "driving_insights": [
    {
      "lap_number": 0,
      "insight_type": "string",
      "distance_m": 0.0,
      "severity": "string",
      "time_loss_estimate_seconds": 0.0,
      "message": "string"
    }
  ],
  "fuel_strategy": {
    "average_fuel_per_lap": 0.0,
    "current_fuel_liters": 0.0,
    "estimated_laps_remaining": 0.0,
    "completed_laps": 0,
    "target_race_laps": 0,
    "laps_to_finish": 0,
    "fuel_needed_to_finish_liters": 0.0,
    "safety_margin_liters": 0.0,
    "fuel_delta_liters": 0.0,
    "can_finish": false,
    "recommended_refuel_liters": 0.0,
    "pit_window_start_lap": 0,
    "pit_window_end_lap": 0,
    "status": "string",
    "recommendation": "string"
  }
}
```

**Response Fields:**

**Session Object:**
- `session_id` - Unique identifier for the session
- `total_laps` - Total number of laps in the session
- `fastest_lap_number` - Lap number of the fastest lap
- `fastest_lap_seconds` - Duration of the fastest lap in seconds
- `laps` - Array of lap summaries

**Lap Object:**
- `lap_number` - Lap number
- `start_timestamp_ms` - Start timestamp in milliseconds
- `end_timestamp_ms` - End timestamp in milliseconds
- `duration_seconds` - Lap duration in seconds
- `average_speed_kmh` - Average speed during the lap
- `min_speed_kmh` - Minimum speed during the lap
- `max_speed_kmh` - Maximum speed during the lap
- `fuel_start_liters` - Fuel at lap start
- `fuel_end_liters` - Fuel at lap end
- `fuel_used_liters` - Fuel consumed during the lap
- `sample_count` - Number of telemetry samples in the lap

**Driving Insight Object:**
- `lap_number` - Lap where the insight was detected
- `insight_type` - Type of insight (e.g., "early_braking", "delayed_throttle", "corner_speed_loss")
- `distance_m` - Distance marker where the issue occurred
- `severity` - Severity level: "low", "medium", or "high"
- `time_loss_estimate_seconds` - Estimated time loss in seconds
- `message` - Human-readable description of the insight

**Fuel Strategy Object:**
- `average_fuel_per_lap` - Average fuel consumption per lap
- `current_fuel_liters` - Current fuel remaining
- `estimated_laps_remaining` - Estimated laps possible with current fuel
- `completed_laps` - Number of laps completed
- `target_race_laps` - Target race distance
- `laps_to_finish` - Remaining laps to complete the race
- `fuel_needed_to_finish_liters` - Fuel needed to finish (including safety margin)
- `safety_margin_liters` - Safety margin applied
- `fuel_delta_liters` - Fuel surplus (positive) or deficit (negative)
- `can_finish` - Boolean indicating if race can be finished with current fuel
- `recommended_refuel_liters` - Amount to refuel (0 if can finish)
- `pit_window_start_lap` - Recommended pit window start (null if can finish)
- `pit_window_end_lap` - Recommended pit window end (null if can finish)
- `status` - Status message
- `recommendation` - Detailed recommendation text

**Status Codes:**
- `200 OK` - Analysis completed successfully
- `400 Bad Request` - Invalid file format or telemetry data
- `422 Unprocessable Entity` - Invalid query parameters

**Error Response:**
```json
{
  "detail": "Error message describing the issue"
}
```

**Example Request:**

```bash
curl -X POST "http://127.0.0.1:8000/analyze?target_race_laps=25&safety_margin_liters=2.0" \
  -F "file=@telemetry.csv"
```

**Example with Python:**

```python
import requests

url = "http://127.0.0.1:8000/analyze"
params = {
    "target_race_laps": 25,
    "safety_margin_liters": 2.0
}

with open("telemetry.csv", "rb") as f:
    files = {"file": ("telemetry.csv", f, "text/csv")}
    response = requests.post(url, params=params, files=files)

if response.status_code == 200:
    data = response.json()
    print(f"Session: {data['session']['session_id']}")
    print(f"Total laps: {data['session']['total_laps']}")
    print(f"Can finish: {data['fuel_strategy']['can_finish']}")
else:
    print(f"Error: {response.json()['detail']}")
```

**Example with JavaScript:**

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const params = new URLSearchParams({
  target_race_laps: 25,
  safety_margin_liters: 2.0
});

fetch(`http://127.0.0.1:8000/analyze?${params}`, {
  method: 'POST',
  body: formData
})
  .then(response => response.json())
  .then(data => {
    console.log('Session:', data.session.session_id);
    console.log('Total laps:', data.session.total_laps);
    console.log('Can finish:', data.fuel_strategy.can_finish);
  })
  .catch(error => console.error('Error:', error));
```

---

### Static Files

Access frontend static files (CSS, JavaScript).

**Endpoint:** `GET /static/{filename}`

**Example:**
```bash
curl http://127.0.0.1:8000/static/app.js
curl http://127.0.0.1:8000/static/styles.css
```

---

### Sample Data

Access sample telemetry files for testing.

**Endpoint:** `GET /sample-data/{filename}`

**Example:**
```bash
curl http://127.0.0.1:8000/sample-data/sample_telemetry.csv
```

---

## Insight Types

The API can detect the following types of driving insights:

### early_braking
Detected when braking is applied earlier or more heavily than the reference lap.

**Thresholds:**
- Brake pressure must be ≥ 25%
- Brake delta must be ≥ 10% compared to reference

**Severity Levels:**
- Low: Delta < 30%
- Medium: Delta 30-55%
- High: Delta ≥ 55%

### delayed_throttle
Detected when throttle application is delayed compared to the reference lap.

**Thresholds:**
- Reference throttle must be ≥ 65%
- Throttle delta must be ≥ 8% compared to reference

**Severity Levels:**
- Low: Delta < 20%
- Medium: Delta 20-45%
- High: Delta ≥ 45%

### corner_speed_loss
Detected when minimum corner speed is lower than the reference lap.

**Thresholds:**
- Steering angle must be ≥ 10° (indicating cornering)
- Speed delta must be ≥ 6 km/h compared to reference

**Severity Levels:**
- Low: Delta < 8 km/h
- Medium: Delta 8-14 km/h
- High: Delta ≥ 14 km/h

---

## Error Handling

### Common Error Scenarios

**Invalid CSV Format:**
```json
{
  "detail": "Only CSV telemetry files are supported."
}
```

**Missing Required Fields:**
```json
{
  "detail": "Telemetry file is missing required fields: speed_kmh, throttle_pct"
}
```

**Invalid Telemetry Data:**
```json
{
  "detail": "Invalid telemetry value on row 42."
}
```

**Multiple Session IDs:**
```json
{
  "detail": "Telemetry file must contain exactly one session_id."
}
```

**Insufficient Fuel Data:**
```json
{
  "detail": "Cannot calculate fuel strategy without fuel usage data."
}
```

**Invalid Target Laps:**
```json
{
  "detail": "target_race_laps must be greater than completed laps."
}
```

**Negative Safety Margin:**
```json
{
  "detail": "safety_margin_liters cannot be negative."
}
```

---

## Rate Limiting

The current version does not implement rate limiting. For production deployments, consider implementing rate limiting at the reverse proxy level.

---

## CORS

The API is configured to allow requests from all origins (`*`). This is suitable for development but should be restricted in production environments.

---

## Running the API

### Development Server

```bash
uvicorn backend.api:app --reload --host 0.0.0.0 --port 8000
```

### Production Server

```bash
uvicorn backend.api:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## API Versioning

The current API version is 0.1.0. Future versions may introduce breaking changes. Version information is available in the API metadata.

---

## Support

For issues, questions, or feature requests, please refer to the project repository.
