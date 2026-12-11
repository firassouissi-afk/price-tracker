# Price Tracker

Fetches a product page, extracts a visible currency price, and appends timestamped observations to CSV.

## Features

- Configurable product-page URL
- CSV history
- Optional email alert using SMTP environment variables

## Tech stack

Python 3.10+ standard library (`urllib`, `html.parser`, `csv`, `smtplib`).

## Installation

```console
python -m pip install -r requirements.txt
```

## Usage

```console
python main.py https://example.com/product --csv prices.csv
```

Check the site's terms and request limits before tracking a page.

For optional email alerts, copy `.env.example` values into your shell environment. `SMTP_HOST`, `ALERT_FROM`, and `ALERT_TO` enable alerts; credentials are optional and should never be committed. The example file contains no secrets.

## How it works

HTML text is parsed and the first currency amount is recorded with an ISO timestamp. An email alert can be configured through environment variables.

## Project structure

```text
06-price-tracker/
├── main.py
├── .env.example
└── tests/
    └── test_price_tracker.py
```

## Running the tests

```console
python -m pytest
```

## Possible improvements

- Add site-specific selectors and scheduled checks
- Support multiple currencies and price thresholds

## License (MIT)

See [LICENSE](LICENSE).
