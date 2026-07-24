from __future__ import annotations

import argparse
import base64
import json
import os
import sys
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


def unlimited_ocr(file_path: Path | str, verbose: bool = False):
    access_token = get_access_token()
    url = f"{base_url}/task?access_token={access_token}"
    create_response = create_task(url, file_path)
    if verbose:
        print(json.dumps(create_response, ensure_ascii=False), file=sys.stderr)

    task_id = create_response["result"]["task_id"]

    query_url = f"{base_url}/task/query?access_token={access_token}"
    while True:
        query_response = query_task(query_url, task_id)
        result = query_response.get("result", {})
        status = result.get("status")
        if verbose:
            print(json.dumps(query_response, ensure_ascii=False), file=sys.stderr)

        if status == "success":
            result_data = result.get("result_data", {})
            raw_text = result_data.get("raw_text", "")
            print(raw_text)
            return
        elif status == "failed":
            error_msg = result.get("error_msg", "Unknown error")
            print(f"OCR failed: {error_msg}", file=sys.stderr)
            sys.exit(1)

        time.sleep(2)


def main():
    parser = argparse.ArgumentParser(description="百度 Unlimited-OCR 图片文字识别")
    parser.add_argument("file_path", type=str, help="图片文件路径")
    parser.add_argument("--verbose", "-v", action="store_true", help="输出完整 JSON 到 stderr")
    args = parser.parse_args()

    file_path = Path(args.file_path)
    if not file_path.exists():
        print(f"File not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    unlimited_ocr(file_path, verbose=args.verbose)


if __name__ == "__main__":
    main()
