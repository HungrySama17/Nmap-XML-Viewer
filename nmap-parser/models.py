from pydantic import BaseModel


class Script(BaseModel):
    id: str
    output: str


class Port(BaseModel):
    port: int
    protocol: str
    state: str
    service: str
    scripts: list[Script] = []


class Host(BaseModel):
    ip: str
    hostnames: list[str] = []
    ports: list[Port] = []
    source_file_id: str
    source_filename: str


class NmapFile(BaseModel):
    id: str
    filename: str


class ParsedResult(BaseModel):
    file: NmapFile
    hosts: list[Host]
