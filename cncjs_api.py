import json
import urllib.request
import urllib.parse
import urllib.error


class CNCjsAPI:

    def __init__(self):
        self.base = "http://127.0.0.1:8000"
        self.token = None

    def authenticate(self):
        request = urllib.request.Request(
            self.base + "/api/signin",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=5) as response:
            data = json.load(response)

        self.token = data["token"]

    def get(self, endpoint):

        if not self.token:
            self.authenticate()

        request = urllib.request.Request(
            self.base + endpoint,
            headers={
                "Authorization": "Bearer " + self.token
            }
        )

        with urllib.request.urlopen(request, timeout=5) as response:
            return json.load(response)

    def get_controllers(self):
        return self.get("/api/controllers")

    def get_program(self, port):
        query = urllib.parse.urlencode({"port": port})
        return self.get("/api/gcode?" + query)
