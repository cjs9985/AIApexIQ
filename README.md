# AIApexIQ

**Faster laps. Smarter strategy.**

AIApexIQ is an AI-powered race intelligence platform that analyzes telemetry and GPS data to help drivers find lost lap time, predict fuel needs, and make smarter pit-stop decisions.

The project focuses on two high-impact motorsport problems:

- **Lap-time optimization** from telemetry and GPS data
- **Fuel and pit strategy assistance** for practice, qualifying, and race sessions

## Problem

Racers often collect valuable telemetry data but struggle to turn it into clear decisions. Traditional telemetry tools can show charts, traces, and logs, but many drivers and small teams still need help answering practical questions:

- Where did I lose time?
- Did I brake too early or too late?
- Was my corner exit slower than my best lap?
- How much fuel do I need to finish?
- When should I pit?
- Can I save fuel without losing too much pace?

AIApexIQ is designed to turn raw race data into actionable insights that drivers and teams can use immediately.

## Target Users

Primary users:

- Sim racers
- Amateur motorsport drivers
- Karting teams
- Track-day drivers
- Racing coaches
- Small race teams

Secondary users:

- Motorsport academies
- Engineering students
- Data-driven driving schools
- Endurance racing teams

## MVP Scope

The first version of AIApexIQ should stay focused and practical. The MVP should analyze uploaded telemetry files, compare laps, identify time-loss patterns, and recommend fuel or pit strategy decisions.

### Core MVP Features

1. **Telemetry Upload**
   - Upload CSV or JSON telemetry files.
   - Validate required fields.
   - Store sessions for analysis.

2. **Lap Analysis**
   - Detect laps and sectors.
   - Identify fastest lap.
   - Compare selected laps against the fastest lap.
   - Show lap time, sector time, and delta.

3. **Performance Insight Engine**
   - Detect early braking.
   - Detect delayed throttle application.
   - Detect lower minimum corner speed.
   - Detect inconsistent lap or sector performance.
   - Generate plain-language driving recommendations.

4. **Fuel Prediction**
   - Calculate average fuel used per lap.
   - Predict laps remaining.
   - Estimate fuel needed to finish.
   - Add configurable safety margin.

5. **Pit Strategy Assistant**
   - Recommend pit window.
   - Estimate refuel amount.
   - Compare simple push vs fuel-save scenarios.
   - Warn about underfueling risk.

## Out of Scope for MVP

To avoid making the first version too cumbersome, these features should be deferred:

- Real-world city traffic prediction
- General fleet route optimization
- Advanced tire degradation modeling
- Full weather-aware strategy simulation
- Autonomous driving control
- Live team radio assistant
- Multi-car race simulation

## Example Telemetry Fields

The MVP should start with a simple telemetry format:

| Field | Description |
| --- | --- |
| `session_id` | Unique session identifier |
| `lap_number` | Current lap number |
| `timestamp_ms` | Timestamp in milliseconds |
| `distance_m` | Distance around the lap in meters |
| `speed_kmh` | Vehicle speed |
| `throttle_pct` | Throttle percentage |
| `brake_pct` | Brake pressure percentage |
| `steering_deg` | Steering angle |
| `gear` | Current gear |
| `rpm` | Engine RPM |
| `fuel_liters` | Remaining fuel |
| `latitude` | Optional GPS latitude |
| `longitude` | Optional GPS longitude |

## Example Insights

AIApexIQ should explain findings in plain language:

> You lost 0.42s in Sector 2 because braking started 18 meters earlier than your fastest lap, and throttle application was delayed by 0.6 seconds at corner exit.

> Average fuel usage is 2.18L per lap. You need 17.4L to finish the race with a 1.5L safety margin.

> Recommended pit window: laps 18-20. Staying out beyond lap 21 increases underfueling risk.

## Recommended Tech Stack

### Frontend

- React or Next.js
- TypeScript
- Tailwind CSS
- Recharts, Plotly, or ECharts for telemetry charts
- Leaflet or Mapbox for GPS track visualization

### Backend

- Python
- FastAPI
- Pandas and NumPy for telemetry processing
- Scikit-learn or LightGBM for future prediction models
- PostgreSQL for structured data

### AI and Analytics

- Rule-based analytics for the MVP
- Regression model for fuel prediction
- Optional LLM layer for natural-language insight summaries
- Future ML model for lap-time loss prediction

## System Flow

```text
User uploads telemetry file
        |
Backend validates and parses data
        |
Telemetry processor separates laps and sectors
        |
Analytics engine compares fastest lap vs selected lap
        |
Fuel model predicts consumption and stint range
        |
Strategy engine recommends pit and fuel plan
        |
Frontend displays dashboard, charts, map, and insights
```

## Planned Project Structure

```text
AIApexIQ/
  README.md
  requirements.txt
  docs/
  sample_data/
  backend/
  frontend/
  models/
  tests/
```

## Roadmap

### Phase 1: Foundation

- Create project structure.
- Add sample telemetry dataset.
- Build telemetry parser.
- Add basic lap summary output.

### Phase 2: Lap Intelligence

- Add fastest-lap detection.
- Add sector comparison.
- Add speed, throttle, and brake analysis.
- Generate first driving insights.

### Phase 3: Fuel Strategy

- Calculate fuel usage per lap.
- Predict fuel needed to finish.
- Recommend pit window.
- Recommend refuel amount.

### Phase 3.5: API Layer

- Expose telemetry analysis through FastAPI.
- Add `GET /health`.
- Add `POST /analyze` for CSV uploads.
- Return lap summary, driving insights, and fuel strategy as JSON.

### Phase 4: Frontend Dashboard

- Build session upload screen.
- Build lap analysis dashboard.
- Add charts for speed, throttle, brake, and delta.
- Add fuel strategy view.

The initial dashboard is served by FastAPI at `http://127.0.0.1:8000`.

### Phase 5: Product Polish ✅

- ✅ Add exportable race reports (JSON and text formats)
- ✅ Add stronger validation and error handling
- ✅ Add user-friendly onboarding and examples
- ✅ Comprehensive test suite
- ✅ Complete documentation

## MVP Success Criteria

The MVP is successful when it can:

- Ingest a telemetry file.
- Detect laps and summarize lap times.
- Identify the fastest lap.
- Compare two laps by sector or distance interval.
- Detect at least three time-loss patterns.
- Calculate average fuel use per lap.
- Estimate fuel needed to finish a race.
- Recommend a basic pit or refuel strategy.
- Present insights clearly in a dashboard or report.

## Quick Start

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/AIApexIQ.git
cd AIApexIQ
```

2. Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Run the development server:
```bash
uvicorn backend.api:app --reload
```

4. Open your browser to `http://127.0.0.1:8000`

### Running Tests

```bash
pytest tests/ -v
```

### Using the Application

1. Click "Sample" to try with example data
2. Or upload your own telemetry CSV file
3. Set target race laps and safety margin
4. Click "Analyze" to generate insights
5. Export results as JSON or text report

## Documentation

- **[User Guide](docs/user-guide.md)** - Complete guide for using AIApexIQ
- **[API Documentation](docs/api.md)** - REST API reference
- **[Telemetry Format](docs/telemetry-data-format.md)** - CSV format specification
- **[Deployment Guide](docs/deployment.md)** - Production deployment instructions

## Features Implemented

✅ **Telemetry Analysis**
- CSV file upload and validation
- Lap detection and summarization
- Fastest lap identification
- Sector and distance-based comparison

✅ **Driving Insights**
- Early braking detection
- Delayed throttle application detection
- Corner speed loss analysis
- Severity classification (low, medium, high)
- Time loss estimation

✅ **Fuel Strategy**
- Average fuel consumption calculation
- Laps remaining estimation
- Fuel needed to finish calculation
- Pit window recommendations
- Safety margin configuration

✅ **Dashboard Interface**
- Real-time API status indicator
- Session metrics display
- Lap summary table
- Interactive lap pace chart
- Driving insights panel with severity indicators
- Fuel strategy recommendations
- Export functionality (JSON and text reports)

✅ **Testing & Quality**
- Comprehensive test suite (pytest)
- 100+ unit tests covering all modules
- API endpoint testing
- Error handling and validation

✅ **Documentation**
- Complete user guide
- API documentation with examples
- Telemetry format specification
- Deployment guide for production

## Technology Stack

**Backend:**
- Python 3.10+
- FastAPI - Modern web framework
- Pandas & NumPy - Data processing
- Uvicorn - ASGI server

**Frontend:**
- Vanilla JavaScript
- HTML5 & CSS3
- SVG charts
- Responsive design

**Testing:**
- pytest - Testing framework
- httpx - HTTP client for API tests

## Project Status

**Current Version:** 0.1.0 (MVP Complete)

All MVP features have been implemented and tested. The project is ready for:
- Production deployment
- User testing and feedback
- Feature enhancements based on user needs

## Contributing

Contributions are welcome! Areas for future enhancement:
- Real-time telemetry streaming
- Advanced tire degradation modeling
- Weather-aware strategy simulation
- Multi-car race simulation
- Machine learning models for lap time prediction
- Track mapping and GPS visualization
- Session persistence and history

## License

[Add your license here]

## One-Sentence Pitch

AIApexIQ turns telemetry and GPS data into faster laps, smarter fuel planning, and better race strategy decisions.
