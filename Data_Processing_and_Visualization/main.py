import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

import matplotlib.pyplot as plt
import requests


SAMPLE_SCORES = [
    {"student": "Student A", "score": 75},
    {"student": "Student B", "score": 85},
    {"student": "Student C", "score": 65},
    {"student": "Student D", "score": 95},
    {"student": "Student E", "score": 80},
]


class MockScoresAPI(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/scores":
            self.send_error(404, "Endpoint not found")
            return

        # Return the sample scores as JSON from the mock API.
        payload = json.dumps(SAMPLE_SCORES).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def fetch_scores(api_url):
    response = requests.get(api_url, timeout=10)
    response.raise_for_status()
    scores = response.json()

    if not isinstance(scores, list) or not scores:
        raise ValueError("The API returned no student scores.")

    # Make sure each API result has a student name and numeric score.
    for entry in scores:
        if (
            not isinstance(entry, dict)
            or not isinstance(entry.get("student"), str)
            or not entry["student"].strip()
            or isinstance(entry.get("score"), bool)
            or not isinstance(entry.get("score"), (int, float))
        ):
            raise ValueError("The API returned student data in an unexpected format.")

    return scores


def display_scores(scores):
    students = [entry["student"] for entry in scores]
    values = [entry["score"] for entry in scores]
    # Calculate the average to print and mark on the chart.
    average = sum(values) / len(values)

    print(f"Average score: {average:.1f}")

    bars = plt.bar(students, values, color="steelblue")
    plt.bar_label(bars)
    plt.axhline(average, color="darkorange", linestyle="--", label=f"Average: {average:.1f}")
    plt.title("Student Test Scores")
    plt.xlabel("Student")
    plt.ylabel("Score")
    plt.ylim(0, 100)
    plt.legend()
    plt.tight_layout()
    plt.show()


def main():
    with HTTPServer(("127.0.0.1", 0), MockScoresAPI) as api_server:
        api_url = f"http://127.0.0.1:{api_server.server_port}/scores"
        api_thread = Thread(target=api_server.serve_forever, daemon=True)
        api_thread.start()

        try:
            print("Fetching student scores from the local mock API...")
            scores = fetch_scores(api_url)
        except (requests.RequestException, ValueError) as error:
            print(f"Could not retrieve student scores: {error}")
            return
        finally:
            api_server.shutdown()
            api_thread.join()

    display_scores(scores)


if __name__ == "__main__":
    main()
