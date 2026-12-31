import time

import httpx

API_URL = "http://localhost:8000"

SAMPLES = [
    ("support-bot", "Write a short reply to a customer asking where their order is."),
    ("support-bot", "A customer was charged twice. Write a two sentence apology."),
    ("invoice-helper", "Explain the difference between an invoice and a receipt."),
    ("invoice-helper", "Write a polite reminder for an overdue invoice."),
    ("study-app", "Explain compound interest to a teenager."),
    ("study-app", "Give three quiz questions about the water cycle."),
    ("playground", "Suggest a name for a small bakery."),
    ("playground", "Summarise why backups matter in one sentence."),
]


def main():
    for number, (app_name, prompt) in enumerate(SAMPLES, start=1):
        response = httpx.post(f"{API_URL}/chat", json={"app_name": app_name, "prompt": prompt}, timeout=90)
        print(f"{number}/{len(SAMPLES)} {app_name}: {response.status_code}")
        # Stay under the free tier rate limit
        time.sleep(5)


if __name__ == "__main__":
    main()
