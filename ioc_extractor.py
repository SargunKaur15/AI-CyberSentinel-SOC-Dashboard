import re

IP_REGEX = r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
URL_REGEX = r"https?://[^\s]+"
HASH_REGEX = r"\b[a-fA-F0-9]{32}\b|\b[a-fA-F0-9]{40}\b|\b[a-fA-F0-9]{64}\b"

def extract_iocs(text: str):
    return {
        "ips": list(set(re.findall(IP_REGEX, text))),
        "urls": list(set(re.findall(URL_REGEX, text))),
        "hashes": list(set(re.findall(HASH_REGEX, text))),
    }
