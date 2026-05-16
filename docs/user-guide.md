# AIApexIQ User Guide

## Welcome to AIApexIQ

AIApexIQ is an AI-powered race intelligence platform that analyzes telemetry and GPS data to help drivers find lost lap time, predict fuel needs, and make smarter pit-stop decisions.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Uploading Telemetry](#uploading-telemetry)
3. [Understanding the Dashboard](#understanding-the-dashboard)
4. [Interpreting Driving Insights](#interpreting-driving-insights)
5. [Fuel Strategy](#fuel-strategy)
6. [Best Practices](#best-practices)
7. [Troubleshooting](#troubleshooting)
8. [FAQ](#faq)

## Getting Started

### Accessing AIApexIQ

1. Open your web browser
2. Navigate to `http://127.0.0.1:8000` (or your deployed URL)
3. You'll see the AIApexIQ dashboard

### Quick Start

1. **Try the Sample Data**
   - Click the "Sample" button to load example telemetry
   - This demonstrates all features without needing your own data

2. **Upload Your Telemetry**
   - Click "Choose File" and select your CSV telemetry file
   - Set your target race laps (default: 20)
   - Set your fuel safety margin (default: 1.5 liters)
   - Click "Analyze"

3. **Review Results**
   - View lap times and performance metrics
   - Read driving insights and recommendations
   - Check fuel strategy and pit window

## Uploading Telemetry

### Preparing Your Data

Your telemetry file must be in CSV format with these required fields:

- `session_id` - Unique session identifier
- `lap_number` - Current lap number
- `timestamp_ms` - Timestamp in milliseconds
- `distance_m` - Distance around the lap in meters
- `speed_kmh` - Vehicle speed
- `throttle_pct` - Throttle percentage (0-100)
- `brake_pct` - Brake pressure percentage (0-100)
- `steering_deg` - Steering angle in degrees
- `gear` - Current gear number
- `rpm` - Engine RPM
- `fuel_liters` - Remaining fuel in liters

**Optional fields:**
- `latitude` - GPS latitude
- `longitude` - GPS longitude

See [Telemetry Data Format](telemetry-data-format.md) for detailed specifications.

### Upload Process

1. **Select File**
   - Click the "Telemetry CSV" file input
   - Choose your prepared CSV file
   - File size limit: 50 MB

2. **Configure Analysis**
   - **Target laps:** How many laps you plan to complete
   - **Safety fuel:** Extra fuel buffer in liters (recommended: 1.5-2.5L)

3. **Analyze**
   - Click "Analyze" button
   - Wait for processing (typically 1-5 seconds)
   - Results appear automatically

### Common Data Sources

**Sim Racing:**
- iRacing (use telemetry export tools)
- Assetto Corsa / ACC
- rFactor 2
- F1 games

**Real-World:**
- AiM Sports data loggers
- MoTeC systems
- RaceCapture
- Harry's LapTimer
- TrackAddict

Most systems can export to CSV format.

## Understanding the Dashboard

### Top Bar

**API Status Indicator:**
- 🟢 Green "API online" - System ready
- 🔴 Red "API offline" - Connection issue

### Control Panel

**Telemetry CSV:** File upload button  
**Target laps:** Race distance (must be greater than completed laps)  
**Safety fuel:** Extra fuel margin in liters  
**Analyze:** Process the telemetry  
**Sample:** Load example data

### Metrics Grid

Four key metrics displayed prominently:

1. **Session** - Your session identifier
2. **Total laps** - Number of laps analyzed
3. **Fastest lap** - Which lap was fastest
4. **Fuel status** - "Ready" or "Pit needed"

### Lap Summary Table

Shows all laps with:
- **Lap number**
- **Time** - Lap duration in seconds
- **Avg speed** - Average speed in km/h
- **Fuel** - Fuel consumed in liters

The fastest lap is highlighted in green in the chart.

### Lap Pace Chart

Visual bar chart showing:
- Each lap's duration
- Fastest lap highlighted in green
- Lap numbers on x-axis
- Time in seconds on y-axis

**Reading the Chart:**
- Taller bars = slower laps
- Shorter bars = faster laps
- Look for consistency or improvement trends

### Driving Insights Panel

Lists detected performance issues with:
- **Insight type** - What was detected
- **Severity** - Low, Medium, or High
- **Message** - Detailed explanation
- **Time loss** - Estimated seconds lost

**Color coding:**
- 🔵 Blue = Low severity
- 🟡 Yellow = Medium severity
- 🔴 Red = High severity

### Fuel Strategy Panel

Shows fuel analysis:
- **Average fuel per lap** - Consumption rate
- **Current fuel** - Remaining fuel
- **Estimated laps remaining** - How far you can go
- **Fuel needed** - Amount needed to finish

**Status:**
- "Can finish" - You have enough fuel
- "Fuel risk" - Pit stop required

**Recommendation:**
- Detailed strategy advice
- Pit window if refueling needed
- Refuel amount if applicable

## Interpreting Driving Insights

### Early Braking

**What it means:**
You're braking earlier or harder than your fastest lap.

**Example:**
> "Lap 3: braking is heavier or earlier near 450m. Brake input is 65% while the reference lap is 35%."

**How to improve:**
- Brake later (if safe)
- Use less initial brake pressure
- Trail brake more gradually
- Build confidence in braking zones

### Delayed Throttle

**What it means:**
You're getting on the throttle later than your fastest lap.

**Example:**
> "Lap 2: throttle is delayed near 780m. You are at 60% while the reference lap is already at 85%."

**How to improve:**
- Apply throttle earlier at corner exit
- Be more aggressive with throttle application
- Improve corner exit speed
- Work on car balance and confidence

### Corner Speed Loss

**What it means:**
Your minimum speed through corners is lower than your fastest lap.

**Example:**
> "Lap 4: corner speed is lower near 320m. Minimum speed opportunity is about 8.5 km/h compared with the reference lap."

**How to improve:**
- Carry more speed through corners
- Optimize racing line
- Improve corner entry technique
- Work on car setup for better grip

### Severity Levels

**Low (Blue):**
- Minor time loss (< 0.1s typically)
- Fine-tuning opportunity
- Focus on consistency

**Medium (Yellow):**
- Moderate time loss (0.1-0.3s typically)
- Clear improvement area
- Worth addressing

**High (Red):**
- Significant time loss (> 0.3s typically)
- Major improvement opportunity
- Priority focus area

## Fuel Strategy

### Understanding Fuel Metrics

**Average Fuel Per Lap:**
- Your typical consumption rate
- Used to predict future needs
- Based on completed laps

**Current Fuel:**
- Remaining fuel at end of last lap
- Starting point for calculations

**Estimated Laps Remaining:**
- How many laps possible with current fuel
- Does not include safety margin
- Assumes consistent consumption

**Fuel Needed:**
- Amount required to finish race
- Includes safety margin
- Accounts for remaining laps

### Fuel Status

**"Can Finish" (Green):**
- You have enough fuel to complete the race
- No pit stop required for fuel
- Shows expected fuel reserve

**"Pit Needed" (Red):**
- Insufficient fuel to finish
- Pit stop or fuel saving required
- Shows fuel deficit

### Pit Window Recommendations

When refueling is needed, you'll see:

**Example:**
> "Pit between laps 18-20 and refuel at least 12.5L."

**Understanding the window:**
- **Start lap:** Earliest safe pit opportunity
- **End lap:** Latest safe pit opportunity
- **Refuel amount:** Minimum fuel to add

**Why pit windows matter:**
- Too early: Carrying extra weight
- Too late: Risk running out of fuel
- Optimal: Balance performance and safety

### Fuel Saving Strategies

If you can't pit:
1. **Lift and coast** - Reduce throttle before braking
2. **Short shift** - Shift earlier to save fuel
3. **Smooth inputs** - Avoid aggressive throttle
4. **Optimize lines** - Reduce unnecessary acceleration

**Trade-offs:**
- Fuel saving typically costs 0.5-2 seconds per lap
- Calculate if time loss is acceptable
- Monitor fuel consumption closely

## Best Practices

### Data Collection

1. **Complete Laps**
   - Include full laps only
   - Avoid in/out laps if possible
   - Minimum 3 laps for good analysis

2. **Consistent Conditions**
   - Same track configuration
   - Similar weather/temperature
   - Consistent fuel load (if possible)

3. **Quality Data**
   - Check sensor accuracy
   - Verify data logging settings
   - Remove obvious errors before upload

### Analysis Workflow

1. **Baseline Session**
   - Start with a clean session
   - Focus on consistency
   - Establish your fastest lap

2. **Identify Patterns**
   - Look for consistent issues
   - Note which corners/sections
   - Prioritize high-severity insights

3. **Targeted Improvement**
   - Work on one issue at a time
   - Re-analyze after changes
   - Track progress over sessions

4. **Fuel Planning**
   - Always include safety margin
   - Account for traffic/incidents
   - Plan pit strategy early

### Interpreting Results

**Don't over-analyze:**
- Focus on consistent patterns
- Ignore one-off anomalies
- Consider track conditions

**Context matters:**
- Traffic can affect lap times
- Setup changes impact performance
- Driver fatigue affects consistency

**Progressive improvement:**
- Small gains add up
- Consistency before speed
- Build confidence gradually

## Troubleshooting

### Upload Issues

**"Only CSV telemetry files are supported"**
- Ensure file has .csv extension
- Convert other formats to CSV first

**"Missing required fields"**
- Check CSV header row
- Verify all required fields present
- See [Telemetry Data Format](telemetry-data-format.md)

**"Invalid telemetry value on row X"**
- Check row X for errors
- Look for non-numeric values
- Verify data types are correct

### Analysis Issues

**"Cannot calculate fuel strategy"**
- Ensure fuel_liters changes between laps
- Check fuel sensor is working
- Verify at least 3 laps with fuel data

**"Target laps must be greater than completed laps"**
- Increase target_race_laps value
- Must be more than laps in your file

**No insights detected**
- All laps may be very similar
- Try comparing different sessions
- Check if fastest lap is representative

### Performance Issues

**Slow upload/analysis**
- Large files take longer
- Check internet connection
- Consider reducing sampling rate

**Dashboard not loading**
- Check API status indicator
- Refresh the page
- Verify server is running

## FAQ

### General Questions

**Q: How many laps do I need?**  
A: Minimum 2 laps, but 3-5 laps provide better analysis. More laps improve fuel strategy accuracy.

**Q: Can I analyze multiple sessions?**  
A: Upload one session at a time. Each file should contain one session_id.

**Q: What sampling rate should I use?**  
A: 10-20 Hz (samples per second) is ideal. Higher rates increase file size without much benefit.

**Q: Does it work with any racing game/sim?**  
A: Yes, as long as you can export telemetry to CSV format with required fields.

### Technical Questions

**Q: What's the maximum file size?**  
A: 50 MB by default. This handles most sessions comfortably.

**Q: Can I use GPS data?**  
A: Yes, include latitude and longitude fields. Currently used for validation; future versions will add track mapping.

**Q: How accurate are the time loss estimates?**  
A: Estimates are based on delta analysis and typical racing scenarios. Actual time loss may vary.

**Q: Can I export the analysis results?**  
A: Currently, results are displayed in the dashboard. Export functionality is planned for future releases.

### Interpretation Questions

**Q: Why is my fastest lap not lap 1?**  
A: Lap 1 often includes warm-up. Fastest lap is typically mid-session when tires and driver are optimal.

**Q: Should I always follow the insights?**  
A: Use insights as guidance. Consider track conditions, setup, and your driving style.

**Q: What if insights conflict with my driving coach?**  
A: Insights are data-driven suggestions. Discuss with your coach and use both perspectives.

**Q: How do I improve consistency?**  
A: Focus on repeating your fastest lap. Work on one corner at a time. Build muscle memory through practice.

### Fuel Strategy Questions

**Q: How much safety margin should I use?**  
A: 1.5-2.5 liters is typical. Increase for:
- Longer races
- Unpredictable conditions
- First time at a track

**Q: What if I can't pit?**  
A: Use fuel-saving techniques (lift and coast, short shifting). Monitor consumption closely.

**Q: Does fuel load affect lap times?**  
A: Yes, heavier fuel loads slow lap times. AIApexIQ uses average consumption from your actual laps.

## Getting Help

### Resources

- **API Documentation:** [docs/api.md](api.md)
- **Telemetry Format:** [docs/telemetry-data-format.md](telemetry-data-format.md)
- **Deployment Guide:** [docs/deployment.md](deployment.md)

### Support

For issues or questions:
1. Check this user guide
2. Review error messages carefully
3. Verify your telemetry file format
4. Check the API documentation

### Tips for Success

1. **Start Simple**
   - Use the sample data first
   - Understand the interface
   - Then upload your own data

2. **Focus on Consistency**
   - Consistent laps are faster than one-off flyers
   - Work on repeating your best lap
   - Reduce variation between laps

3. **Prioritize Insights**
   - Address high-severity issues first
   - Work on one area at a time
   - Re-analyze to track progress

4. **Plan Ahead**
   - Review fuel strategy before the race
   - Know your pit window
   - Have a backup plan

5. **Keep Learning**
   - Compare sessions over time
   - Track your improvement
   - Experiment with different approaches

## Next Steps

Now that you understand AIApexIQ:

1. **Try the sample data** to familiarize yourself with the interface
2. **Upload your own telemetry** from your next session
3. **Review the insights** and identify improvement areas
4. **Apply the recommendations** in your next session
5. **Re-analyze** to measure your progress

Happy racing! 🏁