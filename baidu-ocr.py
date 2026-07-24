from __future__ import annotations

import base64
import os
import time
import requests

from pathlib import Path

API_KEY = os.environ["BAIDU_API_KEY"]
SECRET_KEY = os.environ["BAIDU_SECRET_KEY"]

base_url = "https://aip.baidubce.com/rest/2.0/brain/online/v2/unlimited-ocr-parser"


def get_access_token():
    url = "https://aip.baidubce.com/oauth/2.0/token"
    params = {
        "grant_type": "client_credentials",
        "client_id": API_KEY,
        "client_secret": SECRET_KEY,
    }
    return requests.get(url, params=params, timeout=30).json()["access_token"]


def _post_json(url, data, timeout):
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    response = requests.post(url, headers=headers, data=data, timeout=timeout)
    response.raise_for_status()

    payload = response.json()
    if payload.get("error_code", 0) != 0:
        raise RuntimeError(
            f"OCR API error {payload['error_code']}: {payload.get('error_msg', '')}"
        )
    return payload


def create_task(url, file_path):
    with open(file_path, "rb") as f:
        file_data = base64.b64encode(f.read()).decode()

    return _post_json(
        url,
        {
            "file_data": file_data,
            "file_name": os.path.basename(file_path),
        },
        timeout=120,
    )


def query_task(url, task_id):
    return _post_json(url, {"task_id": task_id}, timeout=60)


def unlimited_ocr(file_path: Path | str):
    access_token = get_access_token()
    url = f"{base_url}/task?access_token={access_token}"
    create_response = create_task(url, file_path)
    print(create_response)

    # task_id is returned in result by create_task and must be used for polling.
    task_id = create_response["result"]["task_id"]

    query_url = f"{base_url}/task/query?access_token={access_token}"
    while True:
        query_response = query_task(query_url, task_id)
        result = query_response.get("result", {})
        status = result.get("status")
        print(query_response)

        if status in {"success", "failed"}:
            break
        time.sleep(2)


def main():
    file_path = "./example/ocr-test.png"
    unlimited_ocr(file_path)

if __name__ == '__main__':
    main()
