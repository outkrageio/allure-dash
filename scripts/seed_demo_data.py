#!/usr/bin/env python3
import argparse
import json
import os
import random
import tempfile
import time
import uuid
import zipfile
from urllib import request


def request_json(method, url, payload=None):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = request.Request(url, data=data, headers=headers, method=method)
    with request.urlopen(req) as resp:
        body = resp.read().decode("utf-8")
        return json.loads(body) if body else None


def upload_zip(url, zip_path):
    boundary = f"----AllureDashBoundary{uuid.uuid4().hex}"
    with open(zip_path, "rb") as f:
        file_bytes = f.read()
    parts = [
        f"--{boundary}\r\n".encode("utf-8"),
        b'Content-Disposition: form-data; name="file"; filename="allure-results.zip"\r\n',
        b"Content-Type: application/zip\r\n\r\n",
        file_bytes,
        b"\r\n",
        f"--{boundary}--\r\n".encode("utf-8"),
    ]
    body = b"".join(parts)
    req = request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    req.add_header("Content-Length", str(len(body)))
    with request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_result(name, status, start_ms, duration_ms, labels=None):
    labels = labels or []
    return {
        "uuid": str(uuid.uuid4()),
        "historyId": uuid.uuid4().hex,
        "testCaseId": uuid.uuid4().hex,
        "name": name,
        "fullName": f"demo.{name.replace(' ', '_').lower()}",
        "status": status,
        "stage": "finished",
        "start": start_ms,
        "stop": start_ms + duration_ms,
        "labels": labels,
    }


def write_allure_zip(results, zip_path):
    with tempfile.TemporaryDirectory() as temp_dir:
        for result in results:
            file_name = f"{result['uuid']}-result.json"
            file_path = os.path.join(temp_dir, file_name)
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(result, f)
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            for file_name in os.listdir(temp_dir):
                zipf.write(os.path.join(temp_dir, file_name), arcname=file_name)


def build_run_results(seed, suite, mix):
    random.seed(seed)
    now_ms = int(time.time() * 1000) - random.randint(0, 60_000)
    results = []
    for i, status in enumerate(mix):
        duration = random.randint(120, 2400)
        labels = [
            {"name": "suite", "value": suite},
            {"name": "severity", "value": random.choice(["blocker", "critical", "normal", "minor"])},
            {"name": "feature", "value": random.choice(["auth", "payments", "search", "profile"])},
        ]
        results.append(
            build_result(
                name=f"{suite} test {i + 1}",
                status=status,
                start_ms=now_ms + i * 500,
                duration_ms=duration,
                labels=labels,
            )
        )
    return results


def ensure_project(api_base, name, description):
    projects = request_json("GET", f"{api_base}/api/v1/projects")
    for project in projects:
        if project["name"] == name:
            return project["id"]
    created = request_json("POST", f"{api_base}/api/v1/projects", {"name": name, "description": description})
    return created["id"]


def seed_project(api_base, project_id, suite, runs_per_project):
    status_mixes = [
        ["passed", "passed", "passed", "failed", "passed", "broken", "skipped"],
        ["passed", "passed", "failed", "passed", "passed", "passed", "skipped"],
        ["passed", "passed", "passed", "passed", "passed", "passed", "passed"],
    ]
    for run_index in range(runs_per_project):
        mix = status_mixes[run_index % len(status_mixes)]
        results = build_run_results(f"{suite}-{run_index}", suite, mix)
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as temp_zip:
            zip_path = temp_zip.name
        try:
            write_allure_zip(results, zip_path)
            upload_zip(f"{api_base}/api/v1/projects/{project_id}/results", zip_path)
        finally:
            os.remove(zip_path)


def main():
    parser = argparse.ArgumentParser(description="Seed demo data into Allure Dashboard.")
    parser.add_argument("--api", default="http://localhost:8000", help="API base URL")
    parser.add_argument("--runs-per-project", type=int, default=3, help="Number of runs to seed per project")
    args = parser.parse_args()

    projects = [
        ("Payments API", "Payment processing and refunds service"),
        ("Mobile App", "iOS + Android release pipeline"),
        ("Web Portal", "Customer-facing web app"),
    ]

    for name, description in projects:
        project_id = ensure_project(args.api, name, description)
        seed_project(args.api, project_id, name.split()[0].lower(), args.runs_per_project)


if __name__ == "__main__":
    main()
