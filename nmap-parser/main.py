import argparse
import uvicorn
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from models import Host, NmapFile, ParsedResult
from parser import parse_nmap_xml

app = FastAPI(title="nmap XML Parser")

# In-memory store: file_id -> ParsedResult
_store: dict[str, ParsedResult] = {}


@app.post("/api/upload", response_model=list[ParsedResult])
async def upload_files(files: list[UploadFile]):
    results: list[ParsedResult] = []
    for f in files:
        content = await f.read()
        try:
            result = parse_nmap_xml(content, f.filename or "unknown.xml")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        _store[result.file.id] = result
        results.append(result)
    return results


@app.get("/api/data")
async def get_data() -> dict:
    files: list[NmapFile] = [r.file for r in _store.values()]
    hosts: list[Host] = []
    for r in _store.values():
        hosts.extend(r.hosts)
    return {"files": [f.model_dump() for f in files], "hosts": [h.model_dump() for h in hosts]}


@app.delete("/api/files/{file_id}")
async def delete_file(file_id: str):
    if file_id not in _store:
        raise HTTPException(status_code=404, detail="File not found")
    del _store[file_id]
    return {"ok": True}


@app.delete("/api/files")
async def delete_all_files():
    _store.clear()
    return {"ok": True}


app.mount("/", StaticFiles(directory="static", html=True), name="static")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    uvicorn.run(app, host="127.0.0.1", port=args.port)
