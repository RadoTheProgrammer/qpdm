import requests
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin
import re


HTML_FILE = Path(__file__).with_name("drapeaux_wikipedia.html")
OUTPUT_DIR = Path(__file__).with_name("drapeaux2")
WIKIPEDIA_URL = "https://fr.wikipedia.org"


def clean_filename(name):
	name = re.sub(r"[^\w\s-]", "", name, flags=re.UNICODE)
	return re.sub(r"\s+", "_", name.strip())


def extract_flags(html):
	soup = BeautifulSoup(html, "html.parser")
	flags = []

	for file_link in soup.select("a.mw-file-description"):
		image = file_link.find("img", src=True)
		cell = file_link.find_parent("td")
		if image is None or cell is None:
			continue

		country_link = next(
			(
				link
				for link in cell.select("a[href*='/wiki/']")
				if link is not file_link and link.get_text(strip=True) != "Drapeau"
			),
			None,
		)
		if country_link is None:
			continue

		flags.append(
			{
				"country": country_link.get_text(" ", strip=True),
				"url": urljoin(WIKIPEDIA_URL, image["src"]),
			}
		)

	unique_flags = {}
	for flag in flags:
		unique_flags.setdefault(flag["country"], flag)
	return list(unique_flags.values())


def download_flags(flags):
	OUTPUT_DIR.mkdir(exist_ok=True)
	downloaded = 0

	with requests.Session() as session:
		session.headers.update({"User-Agent": "qpdm-flag-importer/1.0"})
		for flag in flags:
			filename = f"{clean_filename(flag['country'])}.png"
			destination = OUTPUT_DIR / filename
			response = session.get(flag["url"], timeout=30)
			response.raise_for_status()
			destination.write_bytes(response.content)
			downloaded += 1

	return downloaded


def main():
	html = HTML_FILE.read_text(encoding="utf-8")
	flags = extract_flags(html)
	downloaded = download_flags(flags)
	print(f"{downloaded} drapeaux téléchargés dans {OUTPUT_DIR}")


if __name__ == "__main__":
	main()