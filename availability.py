"""Keep the last validated ZIP outside Git and recheck it before use."""
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile
import requests
from engine import URL, build

CACHE=Path.home()/".cache"/"zippto-night-owl"/"source-v1.1.zip"
LOCAL=Path("zippto_night_owl_v1.1.zip")

def load_checked(cache=CACHE):
    for attempt in range(2):
        try:
            if LOCAL.exists():
                return build(LOCAL.read_bytes()),"local"
            response=requests.get(URL,timeout=(5,20))
            response.raise_for_status()
            result=build(response.content)
        except (requests.RequestException,OSError,BadZipFile,ValueError,AssertionError,KeyError):
            continue
        try:
            cache.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
            with NamedTemporaryFile(dir=cache.parent,delete=False) as temp:
                temp.write(response.content)
            Path(temp.name).replace(cache)
        except OSError:
            pass  # A read-only host can still show the verified live data.
        return result,"source"
    try:
        return build(cache.read_bytes()),"backup"
    except (OSError,BadZipFile,ValueError,AssertionError,KeyError):
        return None,"summary"
