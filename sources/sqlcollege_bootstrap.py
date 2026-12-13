import os, sys, importlib
from pathlib import Path
from js import location
from pyodide.http import pyfetch
import piplite
await piplite.install(["pandas", "sqlalchemy", "requests", "pyyaml", "pyodide-http", "jinja2", "ipywidgets==8.1.9"])
import pyodide_http
pyodide_http.patch_all()

session_response = await pyfetch("/lab/api/session", credentials="include")
if session_response.status != 200:
    raise RuntimeError("Войдите снова через меню File -> Войти снова")
session = await session_response.json()
os.environ["XLMS_RUNTIME"] = "jupyterlite"
os.environ["JUPYTERHUB_API_TOKEN"] = session["api_token"]
os.environ["XLMS_BACKEND_URL"] = str(location.origin) + session["backend_url"]
runtime_dir = Path("/tmp/xlms")
runtime_dir.mkdir(parents=True, exist_ok=True)
for name in ("lite_client.py", "helper.py"):
    response = await pyfetch("/lab/" + name, credentials="include", cache="no-store")
    if response.status != 200:
        raise RuntimeError("Не удалось загрузить модуль " + name)
    (runtime_dir / name).write_bytes(await response.bytes())
if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
importlib.invalidate_caches()
from helper import *
runner.set_url(os.environ["XLMS_BACKEND_URL"])
runner.reload_config()
print("Python готов. Пользователь:", session["email"])
url = os.environ["XLMS_BACKEND_URL"]
from helper import *;runner.set_url(url);runner.logon();schema_name = runner.user_schema

runner.course = 'sql'
runner.material( 'sqldb_an26_online_postgres_team', course_launch='dbsql_an_onl_26_fall')