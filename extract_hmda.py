from pathlib import Path

import requests

BASE_URL = "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv"


def download_hmda(state, year):
    url = f"{BASE_URL}?states={state}&years={year}&loan_types=1,2,3,4"
    folder = Path("data/hmda")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"hmda_{state}_{year}.csv"

    with requests.get(url, timeout=120, stream=True) as response:
        response.raise_for_status()
        with open(path, "wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                file.write(chunk)
    return path


if __name__ == "__main__":
    path = download_hmda("DC", 2024)
    with open(path, encoding="utf-8") as file:
        rows = sum(1 for _ in file) - 1
    print("Fayl:", path)
    print("Hajmi, MB:", round(path.stat().st_size / 1024 / 1024, 1))
    print("Arizalar soni:", rows)