import pytest
from monitoring.database import connect,migrate,add_object
@pytest.fixture
def db(tmp_path):
    conn=connect(tmp_path/"test.db"); migrate(conn); add_object(conn,"asteroid","Asteroids")
    yield conn; conn.close()
