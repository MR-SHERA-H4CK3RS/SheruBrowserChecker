
#!/usr/bin/env python3

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from colorama import Fore, Style, init

init(autoreset=True)

HOST = "127.0.0.1"
PORT = 8080

GREEN = Fore.GREEN
RED = Fore.RED
CYAN = Fore.CYAN
YELLOW = Fore.YELLOW
WHITE = Fore.WHITE


# ---------------- BANNER ----------------

def banner():
    print(CYAN + r"""
  ____  _   _ _____ ____  _   _
 / ___|| | | | ____|  _ \| | | |
 \___ \| |_| |  _| | |_) | | | |
  ___) |  _  | |___|  _ <| |_| |
 |____/|_| |_|_____|_| \_\\___/

       SHERU BROWSER CHECKER
    """)

    print(GREEN + "[SUCCESS] Application initialized")
    print(YELLOW + "[WARNING] Consent is required")
    print(WHITE + "-" * 45)


# ---------------- STATUS SYSTEM ----------------

def status(label, message, color=CYAN):
    print(f"{color}[{label}] {WHITE}{message}")


# ---------------- HTML PAGE ----------------

HTML = r"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sheru Browser Checker</title>

<style>
body {
    background: #101820;
    color: white;
    font-family: Arial, sans-serif;
    text-align: center;
    padding: 25px;
}

.card {
    background: #1d2935;
    padding: 22px;
    border-radius: 14px;
    max-width: 420px;
    margin: auto;
}

button {
    background: #00c853;
    color: white;
    border: none;
    padding: 14px 22px;
    border-radius: 8px;
    font-size: 16px;
    margin-top: 15px;
}

.small {
    color: #b0bec5;
    font-size: 13px;
}
</style>
</head>

<body>
<div class="card">
    <h2>SHERU BROWSER CHECKER</h2>

    <p>
    This test collects browser information, screen dimensions,
    battery status when supported, and public IP information.
    </p>

    <p>
    GPS coordinates are requested separately through your
    browser's location permission.
    </p>

    <p class="small">
    Public IP lookup uses ipapi.co, an external service.
    </p>

    <label>
        <input type="checkbox" id="consent">
        I understand and agree to this browser audit.
    </label>

    <br>

    <button onclick="startAudit()">Start Audit</button>

    <p id="result"></p>
</div>

<script>

async function getBattery() {
    try {
        if (!navigator.getBattery) {
            return {status: "unsupported"};
        }

        const battery = await navigator.getBattery();

        return {
            status: "success",
            level: Math.round(battery.level * 100) + "%",
            charging: battery.charging
        };

    } catch (error) {
        return {status: "error"};
    }
}


async function getPublicIP() {
    try {
        const response = await fetch("https://ipapi.co/json/");

        if (!response.ok) {
            return {status: "error"};
        }

        const data = await response.json();

        return {
            status: "success",
            ip: data.ip || "Unavailable",
            city: data.city || "Unavailable",
            region: data.region || "Unavailable",
            country: data.country_name || "Unavailable"
        };

    } catch (error) {
        return {status: "error"};
    }
}


function getLocation() {
    return new Promise(resolve => {

        if (!navigator.geolocation) {
            resolve({status: "unsupported"});
            return;
        }

        navigator.geolocation.getCurrentPosition(

            position => {
                resolve({
                    status: "success",
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude,
                    accuracy: position.coords.accuracy
                });
            },

            error => {
                if (error.code === 1) {
                    resolve({status: "denied"});
                } else {
                    resolve({status: "error"});
                }
            },

            {
                enableHighAccuracy: true,
                timeout: 15000,
                maximumAge: 0
            }
        );
    });
}


async function startAudit() {

    const result = document.getElementById("result");

    if (!document.getElementById("consent").checked) {
        result.textContent = "Please agree before starting.";
        return;
    }

    result.textContent = "Collecting browser information...";

    const report = {

        screen: {
            width: screen.width,
            height: screen.height,
            pixel_ratio: devicePixelRatio
        },

        browser: {
            user_agent: navigator.userAgent,
            platform: navigator.platform,
            language: navigator.language
        },

        battery: await getBattery(),

        public_ip: await getPublicIP(),

        location: await getLocation()
    };

    try {

        const response = await fetch("/report", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(report)
        });

        if (!response.ok) {
            throw new Error("Server rejected report");
        }

        result.textContent = "Audit completed successfully.";

    } catch (error) {

        result.textContent = "Could not submit audit report.";

    }
}

</script>
</body>
</html>
"""


# ---------------- REPORT HANDLER ----------------

class SheruHandler(BaseHTTPRequestHandler):

    def send_response_data(self, code, data, content_type):
        body = data.encode("utf-8")

        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):

        if self.path != "/":
            self.send_response_data(
                404, "Not found", "text/plain; charset=utf-8"
            )
            return

        self.send_response_data(
            200, HTML, "text/html; charset=utf-8"
        )

    def do_POST(self):

        if self.path != "/report":
            self.send_response_data(
                404, "Not found", "text/plain; charset=utf-8"
            )
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))

            if length <= 0 or length > 16384:
                self.send_response_data(
                    413, "Invalid report size", "text/plain; charset=utf-8"
                )
                return

            raw_data = self.rfile.read(length)
            report = json.loads(raw_data)

            if not isinstance(report, dict):
                raise ValueError("Report must be an object")

            print("\n" + CYAN + "=" * 45)
            print(CYAN + "       SHERU BROWSER AUDIT REPORT")
            print(CYAN + "=" * 45)

            screen = report.get("screen", {})
            browser = report.get("browser", {})
            battery = report.get("battery", {})
            public_ip = report.get("public_ip", {})
            location = report.get("location", {})

            print("\n" + YELLOW + "[SCREEN INFORMATION]")

            if isinstance(screen, dict):
                status("SUCCESS", f"Resolution: {screen.get('width')} x {screen.get('height')}", GREEN)
                status("INFO", f"Pixel ratio: {screen.get('pixel_ratio')}")
            else:
                status("ERROR", "Invalid screen information", RED)

            print("\n" + YELLOW + "[BROWSER INFORMATION]")

            if isinstance(browser, dict):
                status("SUCCESS", f"User Agent: {browser.get('user_agent')}", GREEN)
                status("INFO", f"Platform: {browser.get('platform')}")
                status("INFO", f"Language: {browser.get('language')}")
            else:
                status("ERROR", "Invalid browser information", RED)

            print("\n" + YELLOW + "[BATTERY INFORMATION]")

            if isinstance(battery, dict):
                battery_status = battery.get("status")

                if battery_status == "success":
                    status("SUCCESS", f"Level: {battery.get('level')}", GREEN)
                    status("INFO", f"Charging: {battery.get('charging')}")
                elif battery_status == "unsupported":
                    status("UNSUPPORTED", "Battery API unavailable", YELLOW)
                else:
                    status("ERROR", "Battery information unavailable", RED)
            else:
                status("ERROR", "Invalid battery information", RED)

            print("\n" + YELLOW + "[PUBLIC IP INFORMATION]")

            if isinstance(public_ip, dict):
                if public_ip.get("status") == "success":
                    status("SUCCESS", f"IP: {public_ip.get('ip')}", GREEN)
                    status("INFO", f"City: {public_ip.get('city')}")
                    status("INFO", f"Region: {public_ip.get('region')}")
                    status("INFO", f"Country: {public_ip.get('country')}")
                else:
                    status("ERROR", "IP lookup unavailable", RED)
            else:
                status("ERROR", "Invalid IP information", RED)

            print("\n" + YELLOW + "[LOCATION INFORMATION]")

            if isinstance(location, dict):
                location_status = location.get("status")

                if location_status == "success":
                    status("SUCCESS", "Location permission granted", GREEN)
                    status("INFO", f"Latitude: {location.get('latitude')}")
                    status("INFO", f"Longitude: {location.get('longitude')}")
                    status("INFO", f"Accuracy: {location.get('accuracy')} meters")
                elif location_status == "denied":
                    status("DENIED", "Visitor denied location permission", RED)
                elif location_status == "unsupported":
                    status("UNSUPPORTED", "Geolocation unavailable", YELLOW)
                else:
                    status("ERROR", "Location unavailable", RED)
            else:
                status("ERROR", "Invalid location information", RED)

            print("\n" + YELLOW + "[SECURITY WARNING]")
            print(WHITE + "Use only in controlled and authorized environments.")
            print(WHITE + "Respect privacy and obtain informed consent.")
            print(CYAN + "=" * 45 + "\n")

            self.send_response_data(
                200, "Report received", "text/plain; charset=utf-8"
            )

        except (ValueError, json.JSONDecodeError):
            self.send_response_data(
                400, "Invalid report", "text/plain; charset=utf-8"
            )

        except Exception:
            self.send_response_data(
                500, "Server error", "text/plain; charset=utf-8"
            )

    def log_message(self, format, *args):
        pass


# ---------------- MAIN ----------------

def main():

    banner()

    server = HTTPServer((HOST, PORT), SheruHandler)

    status("SUCCESS", f"Server running at http://{HOST}:{PORT}", GREEN)
    status("INFO", "Press CTRL+C to stop the server")

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        status("WARNING", "Server stopped by user", YELLOW)

    finally:
        server.server_close()


if __name__ == "__main__":
    main()
