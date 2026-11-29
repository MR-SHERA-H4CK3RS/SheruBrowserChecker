
# SheruBrowserChecker

A consent-based browser information auditing tool built with Python.

## Features

- Screen information
- Battery information (when supported)
- Permission-based geolocation
- Public IP information
- Browser information
- Colored terminal status messages

## Requirements

- Python 3
- Termux or another Python environment
- Chrome or another modern browser

## Installation

```bash
git clone https://github.com/MR-SHERA-H4CK3RS/SheruBrowserChecker.git
cd SheruBrowserChecker
pip install -r requirements.txt
```

## Usage

```bash
python SheruBrowserChecker.py
```

Open the local server in your browser:

http://127.0.0.1:8080

For remote HTTPS testing, use a properly configured HTTPS tunnel.

## Privacy

- The visitor must explicitly agree before the audit starts.
- GPS requires separate browser permission.
- Reports are printed in the terminal and are not saved by this application.
- Public IP lookup uses an external service.
- Do not use without authorization and informed consent.

## Disclaimer

Use only in controlled and authorized environments.
Respect privacy and applicable laws.
