import hashlib
from lxml import etree
from models import Host, NmapFile, ParsedResult, Port, Script


def parse_nmap_xml(content: bytes, filename: str) -> ParsedResult:
    file_id = hashlib.md5(content).hexdigest()[:12]
    nmap_file = NmapFile(id=file_id, filename=filename)

    try:
        root = etree.fromstring(content)
    except etree.XMLSyntaxError as e:
        raise ValueError(f"Invalid XML in {filename}: {e}")

    hosts: list[Host] = []

    for host_el in root.findall(".//host"):
        status = host_el.find("status")
        if status is None or status.get("state") != "up":
            continue

        ip = ""
        for addr in host_el.findall("address"):
            if addr.get("addrtype") in ("ipv4", "ipv6"):
                ip = addr.get("addr", "")
                break
        if not ip:
            continue

        hostnames: list[str] = []
        for hn in host_el.findall(".//hostname"):
            name = hn.get("name", "")
            if name and name not in hostnames:
                hostnames.append(name)

        ports: list[Port] = []
        for port_el in host_el.findall(".//port"):
            state_el = port_el.find("state")
            if state_el is None:
                continue

            service_el = port_el.find("service")
            service_name = service_el.get("name", "") if service_el is not None else ""

            scripts: list[Script] = []
            for script_el in port_el.findall("script"):
                sid = script_el.get("id", "")
                output = script_el.get("output", "")
                if not output:
                    output = _extract_script_text(script_el)
                if sid:
                    scripts.append(Script(id=sid, output=output))

            ports.append(Port(
                port=int(port_el.get("portid", 0)),
                protocol=port_el.get("protocol", "tcp"),
                state=state_el.get("state", ""),
                service=service_name,
                scripts=scripts,
            ))

        hosts.append(Host(
            ip=ip,
            hostnames=hostnames,
            ports=ports,
            source_file_id=file_id,
            source_filename=filename,
        ))

    return ParsedResult(file=nmap_file, hosts=hosts)


def _extract_script_text(script_el: etree._Element) -> str:
    parts: list[str] = []
    for elem in script_el.iter():
        if elem.tag == "elem":
            key = elem.get("key", "")
            val = (elem.text or "").strip()
            parts.append(f"{key}: {val}" if key else val)
        elif elem.tag == "table":
            key = elem.get("key", "")
            if key:
                parts.append(f"[{key}]")
    return "\n".join(parts)
