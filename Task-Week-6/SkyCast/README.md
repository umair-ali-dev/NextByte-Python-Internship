# SkyCast

A desktop weather app that shows current conditions and a 5-day forecast for any city.
It uses the free [Open-Meteo API](https://open-meteo.com/), so no API key is needed.

## Run

Requires Python 3.10 or newer. No extra packages are needed.

```
python app.py
```

## Structure

| File | Purpose |
|------|---------|
| `app.py` | Tkinter interface |
| `weather_service.py` | API requests, data parsing and error handling |

Requests run in a background thread, so the window stays responsive.

## Error Handling

| Situation | What the user sees |
|-----------|--------------------|
| Empty or one-letter input | Asked to enter at least 2 characters |
| Unknown city | No city found, check the spelling |
| No internet | Asked to check the connection |
| Slow response | Request timed out |
| Too many requests | Asked to wait and retry |
| Other server error | Error with the HTTP code |
| Unexpected data | Asked to try again later |

## Sample Inputs

| Input | Result |
|-------|--------|
| `Hyderabad` | Weather for the top matching city |
| `London` | Weather for London |
| `xyzabc123` | "No city found" message |
| `a` | Input validation message |
