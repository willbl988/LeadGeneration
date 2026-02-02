# Rowell, GA Lead Generation Agent

This project provides a lightweight lead generation agent for a website development business focused on the Rowell, GA area. It discovers nearby businesses and scores them based on website maturity (no website, only a Facebook page, or an aging site).

## What it does

- Uses Google Places to find nearby businesses in Rowell, GA.
- Checks each business for a website.
- Flags businesses that only list Facebook pages or have no website.
- Estimates website age using domain WHOIS data.
- Produces a CSV report with scores and notes.

## Quick start

1. Create a Python virtual environment.
2. Install dependencies.
3. Set the required API keys in your environment.
4. Run the scan.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
export GOOGLE_PLACES_API_KEY="your-key"
leadgen --location "Rowell, GA" --radius-miles 15 --output leads.csv
```

## Configuration

The agent relies on these environment variables:

- `GOOGLE_PLACES_API_KEY`: Google Places API key for nearby search + details.
- `WHOIS_API_KEY`: Optional; use if you have a WHOIS API provider. If omitted, the agent will skip domain age scoring.

## Output

The CSV report includes:

- Business name
- Address
- Website
- Website age (years)
- Lead score
- Notes

## Notes

- Rowell, GA appears near the Cartersville area. Adjust radius as needed for coverage.
- Review the generated CSV before outreach to validate results.
