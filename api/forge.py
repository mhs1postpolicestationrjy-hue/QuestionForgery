from http.server import BaseHTTPRequestHandler
import json
import random


BANKS = {
    "mat_series": [
        ("Find the next number in the series: 3, 7, 15, 31, 63, ?", ["125", "126", "127", "128"], 3, "K3"),
        ("What comes next in the sequence: 5, 11, 23, 47, ?", ["93", "95", "94", "96"], 2, "K3"),
        ("Complete the series: 2, 6, 12, 20, 30, ?", ["36", "40", "42", "44"], 3, "K3"),
        ("Find the missing term: 4, 9, 19, 39, ?", ["79", "78", "80", "77"], 1, "K3"),
    ],
    "mat_logic": [
        ("If CAT = 24 and DOG = 26, then BAT = ?", ["21", "22", "23", "24"], 3, "K2"),
        ("Pointing to a boy, a woman says he is the son of my only brother. Who is he to her?", ["Son", "Nephew", "Brother", "Cousin"], 2, "K4"),
        ("A person walks 12 km North, turns right and walks 5 km. Distance from start?", ["7 km", "13 km", "17 km", "15 km"], 2, "K3"),
        ("Book : Reading :: Pen : ?", ["Drawing", "Writing", "Paper", "Ink"], 2, "K2"),
    ],
    "sat_science": [
        ("Which instrument measures atmospheric pressure?", ["Hygrometer", "Barometer", "Anemometer", "Lactometer"], 2, "K1"),
        ("Chemical formula of washing soda is:", ["NaHCO3", "Na2CO3.10H2O", "CaSO4.2H2O", "NaCl"], 2, "K1"),
        ("Which plant tissue transports water upward from roots?", ["Phloem", "Stomata", "Xylem", "Cambium"], 3, "K2"),
        ("SI unit of electric current is:", ["Volt", "Ohm", "Ampere", "Watt"], 3, "K1"),
    ],
    "sat_math": [
        ("If 15% of x is 45, what is the value of x?", ["250", "300", "350", "400"], 2, "K3"),
        ("Sum of interior angles of a hexagon is:", ["540 deg", "720 deg", "900 deg", "360 deg"], 2, "K2"),
        ("Area of a circle with radius 7 cm (pi = 22/7) is:", ["44 sq.cm", "77 sq.cm", "154 sq.cm", "308 sq.cm"], 3, "K3"),
        ("If 5^x + 5^x + 5^x = 75, then x = ?", ["2", "5", "3", "1"], 1, "K3"),
    ],
}


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = {}

        bank_key = payload.get("bank", "mat_series")
        count = max(1, min(90, int(payload.get("count", 10))))
        easy_pct = int(payload.get("easy_pct", 30))
        med_pct = int(payload.get("med_pct", 40))

        n_easy = int(round(count * easy_pct / 100.0))
        n_med = int(round(count * med_pct / 100.0))
        diffs = ["Easy"] * n_easy + ["Medium"] * n_med
        while len(diffs) < count:
            diffs.append("Hard")
        diffs = diffs[:count]
        random.shuffle(diffs)

        pool = BANKS.get(bank_key, BANKS["mat_series"])
        questions = []
        for idx, diff in enumerate(diffs):
            stem, opts, ans, bloom = pool[idx % len(pool)]
            questions.append({
                "number": idx + 1,
                "section": "",
                "direction": "",
                "stem": f"[{diff}] {stem}",
                "options": list(opts),
                "answer": ans,
                "difficulty": diff,
                "bloom": bloom,
                "diagram": None,
            })

        body = json.dumps({"questions": questions}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
