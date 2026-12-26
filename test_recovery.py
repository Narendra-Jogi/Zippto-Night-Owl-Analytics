from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from zipfile import BadZipFile
import requests
import pandas as pd
from availability import load_checked
from engine import numerical_checks

sample=pd.DataFrame(dict(gmv=[100,-1],discount=[0,101],refund=[0,-1],delivery_fee=[0,-2],
                         promised_minutes=[10,0],delivered_minutes=[8,None]))
assert list(numerical_checks(sample).values())==[1]*6
with TemporaryDirectory() as folder:
    path=Path(folder)/"backup.zip"
    result,source=load_checked(path)
    assert source=="source" and path.exists()
    assert result[2]["Delivered"]==316981 and not any(result[2]["Numerical checks"].values())
    assert result[0].query("band=='Day'").delivery_fee.sum()==2165745
    del result
    with patch("availability.requests.get",side_effect=requests.Timeout):
        result,source=load_checked(path)
        assert source=="backup" and len(result[3])==12
        del result
        path.write_bytes(b"broken")
        assert load_checked(path)==(None,"summary")
    print("Source, revalidated backup, broken backup and six invalid values checked")

from streamlit.testing.v1 import AppTest
with patch("availability.load_checked",return_value=(None,"summary")):
    app=AppTest.from_file("app.py",default_timeout=60).run()
    assert not app.exception
    assert "Summary only" in app.warning[0].value
    assert any(b.label=="Retry data connection" for b in app.button)
    assert not app.selectbox
    print("Cold-start fallback summary displayed without interactive filters")
