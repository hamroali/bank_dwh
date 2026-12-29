import requests

BASE_URL = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/all"


def fetch_rates(day):
    url = f"{BASE_URL}/{day}/"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


rates = fetch_rates("2026-12-19")
print("Valyutalar soni:", len(rates))
print(rates[0])

if __name__ == "__main__":
    rates = fetch_rates("2026-12-19")
    print("Valyutalar soni:", len(rates))
    print(rates[0])