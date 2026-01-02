from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import requests

HOST = "0.0.0.0"
PORT = 8080

NEIR_API = "https://neir.btrc.gov.bd/services/NEIRPortalService/api/imei-status-check"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 10)",
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json",
    "Origin": "https://neir.btrc.gov.bd",
    "Referer": "https://neir.btrc.gov.bd/homepage"
}

CREDIT = {
    "channel": "https://t.me/SPEED_X_OFFICIAL1",
    "owner": "https://t.me/NIROB_BBZ"
}

# 🔥 FIXED IMEI VALIDATION
# minimum 14 digits, maximum unlimited
def valid_imei(imei):
    return imei.isdigit() and len(imei) >= 14


class IMEIHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if not self.path.startswith("/api/check-imei="):
            self.send_error(404, "Invalid endpoint")
            return

        imei = self.path.split("=", 1)[-1]

        response = {
            "success": False,
            "credit": CREDIT
        }

        # ❌ IMEI validation
        if not valid_imei(imei):
            response.update({
                "status": "INVALID_IMEI",
                "message": "⚠️ IMEI number must be at least 14 digits (14 or more supported)."
            })
            self.send_json(response)
            return

        try:
            r = requests.post(
                NEIR_API,
                headers=HEADERS,
                json={"imei": imei},
                timeout=15
            )

            j = r.json()

            if j.get("success") is True:
                msg = j.get("replyMessage", {}).get("msg")

                if msg == "WL":
                    response.update({
                        "success": True,
                        "status": "REGISTERED",
                        "message": "✅ This IMEI number is registered and valid.",
                        "imei": imei
                    })

                elif msg == "NF":
                    response.update({
                        "status": "NOT_REGISTERED",
                        "message": "❌ This IMEI number is not registered. Validity check not possible.",
                        "imei": imei
                    })
                else:
                    response.update({
                        "status": "UNKNOWN",
                        "message": "⚠️ Unknown response from NEIR server."
                    })
            else:
                response.update({
                    "status": "SERVER_ERROR",
                    "message": "⚠️ Server problem. Please try again later."
                })

        except Exception:
            response.update({
                "status": "SERVER_ERROR",
                "message": "⚠️ Unable to reach NEIR server."
            })

        self.send_json(response)

    def send_json(self, data):
        body = json.dumps(data, indent=4).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("===================================")
    print(" NEIR IMEI API SERVER RUNNING")
    print("===================================")
    print("Endpoint:")
    print("/api/check-imei=<IMEI_NUMBER>")
    print("Example:")
    print("https://YOUR_DOMAIN/api/check-imei=12345678901234")
    print("===================================")

    server = HTTPServer((HOST, PORT), IMEIHandler)
    server.serve_forever()
