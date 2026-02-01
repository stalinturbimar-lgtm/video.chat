from http.server import HTTPServer, BaseHTTPRequestHandler
import json, uuid

PORT = 8000

# room -> { users: {uid: queue[]} }
rooms = {}

class Handler(BaseHTTPRequestHandler):

    def send_json(self, data, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(open("index.html","rb").read())

        elif self.path == "/poll":
            uid = self.headers["User-ID"]
            room = self.headers["Room-Code"]

            if room not in rooms or uid not in rooms[room]:
                self.send_json([])
                return

            queue = rooms[room][uid]
            rooms[room][uid] = []
            self.send_json(queue)

    def do_POST(self):
        length = int(self.headers.get("Content-Length",0))
        data = json.loads(self.rfile.read(length))

        # CREAR SALA
        if self.path == "/create":
            room = data["room"]
            uid = str(uuid.uuid4())
            rooms[room] = { uid: [] }
            self.send_json({"uid": uid})

        # UNIRSE
        elif self.path == "/join":
            room = data["room"]
            if room not in rooms:
                self.send_json({"error":"Sala no existe"},404)
                return

            uid = str(uuid.uuid4())
            rooms[room][uid] = []

            for u in rooms[room]:
                if u != uid:
                    rooms[room][u].append({"join": uid})

            self.send_json({"uid": uid})

        # SEÑALES WEBRTC
        elif self.path == "/signal":
            room = self.headers["Room-Code"]
            target = data["target"]
            sender = self.headers["User-ID"]

            if room in rooms and target in rooms[room]:
                rooms[room][target].append({
                    "from": sender,
                    "data": data["data"]
                })
            self.send_json({})

