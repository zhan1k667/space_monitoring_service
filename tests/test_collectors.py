import json
import pytest
from monitoring import collectors
from monitoring.collectors import DataSourceError

class Response:
    text="<table><tr><th>Launch</th></tr><tr><td>Rocket</td></tr></table>"
    def raise_for_status(self): pass
    def json(self): return {"near_earth_objects":{}}

def test_json_cache(tmp_path,monkeypatch):
    calls=[]
    monkeypatch.setattr(collectors.requests,"get",lambda *a,**k:calls.append(1) or Response())
    p=tmp_path/"x.json"
    assert collectors.request_json("https://example.test",p)=={"near_earth_objects":{}}
    collectors.request_json("https://example.test",p)
    assert len(calls)==1
def test_json_retry_failure(tmp_path,monkeypatch):
    calls=[]
    def fail(*a,**k):
        calls.append(1); raise collectors.requests.Timeout("timeout")
    monkeypatch.setattr(collectors.requests,"get",fail)
    monkeypatch.setattr(collectors.time,"sleep",lambda _:None)
    with pytest.raises(DataSourceError): collectors.request_json("https://x",tmp_path/"x",retries=2)
    assert len(calls)==2
def test_nasa_unexpected_format(tmp_path,monkeypatch):
    monkeypatch.setattr(collectors,"request_json",lambda *a,**k:{"wrong":[]})
    with pytest.raises(DataSourceError): collectors.nasa_asteroids("key",tmp_path)
def test_html_cache(tmp_path,monkeypatch):
    p=tmp_path/"space_launches.html"; p.parent.mkdir(exist_ok=True); p.write_text(Response.text)
    result=collectors.launch_table("unused",tmp_path)
    assert len(result)==1
def test_html_unexpected_format(tmp_path,monkeypatch):
    p=tmp_path/"space_launches.html"; p.parent.mkdir(exist_ok=True); p.write_text("no tables")
    with pytest.raises(DataSourceError): collectors.launch_table("unused",tmp_path)
