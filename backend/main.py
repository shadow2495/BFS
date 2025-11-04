import os
import shutil
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from ipfs_utils import upload_to_ipfs
from blockchain_utils import upload_metadata_to_blockchain, get_all_files


load_dotenv()


app = FastAPI()


app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)


UPLOAD_DIR = "tmp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.post("/upload")
async def upload(file: UploadFile = File(...), file_type: str = Form(...)):
	# save to tmp
	temp_path = os.path.join(UPLOAD_DIR, file.filename)
	try:
		with open(temp_path, "wb") as buffer:
			shutil.copyfileobj(file.file, buffer)

		ipfs_hash = upload_to_ipfs(temp_path)
		tx_hash = upload_metadata_to_blockchain(file.filename, ipfs_hash, file_type)

		return {"ipfs_hash": ipfs_hash, "tx_hash": tx_hash}
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))
	finally:
		try:
			os.remove(temp_path)
		except Exception:
			pass
	# save to tmp
	temp_path = os.path.join(UPLOAD_DIR, file.filename)
	try:
		with open(temp_path, "wb") as buffer:
			shutil.copyfileobj(file.file, buffer)

		ipfs_hash = upload_to_ipfs(temp_path)
		tx_hash = upload_metadata_to_blockchain(file.filename, ipfs_hash, file_type)

		return {"ipfs_hash": ipfs_hash, "tx_hash": tx_hash}
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))
	finally:
		try:
			os.remove(temp_path)
		except Exception:
			pass


@app.get("/files")
async def files():
	try:
		files = get_all_files()
		return files
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))