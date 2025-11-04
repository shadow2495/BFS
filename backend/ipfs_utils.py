import os
import requests


PINATA_API_KEY = os.getenv("PINATA_API_KEY")
PINATA_SECRET = os.getenv("PINATA_SECRET")


def upload_to_ipfs(filepath: str) -> str:
	"""Uploads a file to Pinata and returns the IPFS hash (CID)."""
	url = "https://api.pinata.cloud/pinning/pinFileToIPFS"
	with open(filepath, "rb") as f:
		files = {"file": (os.path.basename(filepath), f)}
		headers = {
			"pinata_api_key": PINATA_API_KEY,
			"pinata_secret_api_key": PINATA_SECRET
		}
		response = requests.post(url, files=files, headers=headers)
		response.raise_for_status()
		return response.json()["IpfsHash"]