import json
import os
import time
import urllib.request
from urllib.parse import quote


class Record(dict):
    def __getattr__(self, name):
        if name not in self:
            raise AttributeError(name)
        return self[name]


class Resource:
    def __init__(self, client, path):
        self.client = client
        self.path = path

    def call(self, method="GET", id="", action="", body=None, raw=False):
        path = "/".join([self.path] + [quote(v, safe="") for v in (id, action) if v])
        return self.client.request(method, path, body, raw)

    def list(self):
        return self.call()

    def get(self, id):
        return self.call(id=id)

    def create(self, **data):
        return self.call("POST", body=data)

    def update(self, id, **data):
        return self.call("PATCH", id, body=data)

    def delete(self, id):
        return self.call("DELETE", id)

    def download(self, id):
        return self.call("GET", id, "download", raw=True)

    def start(self, **data):
        return self.create(**data)

    def wait(self, id, timeout=300):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            row = self.get(id)
            if row.status not in ("pending", "running"):
                return row
            time.sleep(0.4)
        raise TimeoutError(id)


class SwarmXClient:
    def __init__(self, base_url=None, api_key=None, workspace=None):
        self.url = (base_url or os.getenv("SWARM_URL", "http://127.0.0.1:8000")).rstrip(
            "/"
        ) + "/api/v1/"
        self.headers = {
            "Content-Type": "application/json",
            "X-Workspace": workspace or os.getenv("SWARM_WORKSPACE", "local"),
        }
        key = api_key or os.getenv("SWARM_KEY")
        if key:
            self.headers["Authorization"] = "Bearer " + key
        for name in "agents teams workflows executions approvals artifacts usage schedules memory knowledge evaluations benchmarks plans providers tools messages blackboard prompts".split():
            setattr(self, name, Resource(self, name))
        self.mcp = Resource(self, "mcp/servers")

    def request(self, method, path, body=None, raw=False):
        data = json.dumps(body or {}).encode() if method in ("POST", "PATCH") else None
        request = urllib.request.Request(
            self.url + path, data, headers=self.headers, method=method
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            content = response.read()
        return content if raw else json.loads(content, object_hook=Record)
