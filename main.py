"""Track a product-page price in a CSV file."""

from __future__ import annotations

import argparse
import csv
import os
import re
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

PRICE_PATTERN = re.compile(r"(?:[$€£]\s*\d[\d,.]*|\d[\d,.]*\s*(?:USD|EUR|GBP))", re.I)


class TextExtractor(HTMLParser):
    """Collect human-readable text from HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def extract_price(html: str) -> str:
    """Find the first currency-like amount in an HTML page."""
    parser = TextExtractor()
    parser.feed(html)
    match = PRICE_PATTERN.search(" ".join(parser.parts))
    if not match:
        raise ValueError("No visible currency price was found.")
    return match.group(0).strip()


def fetch_price(url: str) -> str:
    """Fetch a page and extract a price with a short timeout."""
    request = Request(url, headers={"User-Agent": "PriceTracker/1.0"})
    with urlopen(request, timeout=10) as response:
        return extract_price(response.read().decode("utf-8", errors="replace"))


def record_price(path: Path, url: str, price: str) -> None:
    """Append one timestamped observation to a CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        if new_file:
            writer.writerow(["timestamp_utc", "url", "price"])
        writer.writerow([datetime.now(timezone.utc).isoformat(), url, price])


def send_alert(price: str) -> None:
    """Send an optional email when SMTP settings are present."""
    host = os.getenv("SMTP_HOST")
    sender = os.getenv("ALERT_FROM")
    recipient = os.getenv("ALERT_TO")
    if not all((host, sender, recipient)):
        return
    message = EmailMessage()
    message["Subject"] = "Price tracker update"
    message["From"] = sender
    message["To"] = recipient
    message.set_content(f"Observed product price: {price}")
    with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=10) as server:
        server.starttls()
        username = os.getenv("SMTP_USERNAME")
        password = os.getenv("SMTP_PASSWORD")
        if username and password:
            server.login(username, password)
        server.send_message(message)


def main() -> None:
    """Run one price check."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--csv", type=Path, default=Path("prices.csv"))
    args = parser.parse_args()
    try:
        price = fetch_price(args.url)
        record_price(args.csv, args.url, price)
        send_alert(price)
        print(f"Recorded {price} in {args.csv}")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
