import os
import json
from web3 import Web3
from dotenv import load_dotenv


load_dotenv()


RPC_URL = os.getenv("SEPOLIA_RPC_URL")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
ACCOUNT_ADDRESS = os.getenv("ACCOUNT_ADDRESS")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")


w3 = Web3(Web3.HTTPProvider(RPC_URL))


# ABI - Load from Hardhat artifacts
ABI_PATH = "artifacts/contracts/FileStorage.sol/FileStorage.json"
with open(ABI_PATH, "r") as f:
	artifact = json.load(f)
	ABI = artifact.get("abi")


contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=ABI)


def upload_metadata_to_blockchain(file_name: str, file_hash: str, file_type: str) -> str:
	nonce = w3.eth.get_transaction_count(ACCOUNT_ADDRESS)
	txn = contract.functions.uploadFile(file_name, file_hash, file_type).build_transaction({
		"from": ACCOUNT_ADDRESS,
		"nonce": nonce,
		"gas": 400000,
		"gasPrice": w3.to_wei("10", "gwei")
	})

	signed_txn = w3.eth.account.sign_transaction(txn, private_key=PRIVATE_KEY)
	tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
	return w3.to_hex(tx_hash)




def get_all_files():
	return contract.functions.getAllFiles().call()