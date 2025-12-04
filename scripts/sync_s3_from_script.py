#!/usr/bin/env python3
"""
sync_s3_from_sd.py

Finds a mounted filesystem that contains wifi.json at its root,
reads AWS credentials + bucket from that file, creates an s3_folder
on that same filesystem, and syncs the S3 bucket *into* that folder.

Intended for Raspberry Pi OS (64-bit, headless).
"""

import json
import os
import subprocess
import sys
from typing import Optional

WIFI_JSON_NAME = "wifi.json"
TARGET_FOLDER_NAME = "s3_folder"


def debug(msg: str) -> None:
    # You can redirect this to a log file if you like
    print(f"[sync_s3_from_sd] {msg}", file=sys.stderr)


def find_mount_with_wifi() -> Optional[str]:
    """
    Scan /proc/mounts for a mount point that has wifi.json at its root.
    Returns the mount point path, or None if not found.
    """
    mount_points = []

    try:
        with open("/proc/mounts", "r", encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2:
                    mount_points.append(parts[1])
    except Exception as e:
        debug(f"Error reading /proc/mounts: {e}")
        return None

    for mnt in mount_points:
        wifi_path = os.path.join(mnt, WIFI_JSON_NAME)
        if os.path.isfile(wifi_path):
            debug(f"Found {WIFI_JSON_NAME} on mount: {mnt}")
            return mnt

    return None


def load_config(wifi_path: str) -> dict:
    """
    Load wifi.json and normalize keys.
    """
    with open(wifi_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    # Support a couple of alternative key names just in case
    key_id = cfg.get("aws_access_key_id") or cfg.get("aws_key_id")
    secret = cfg.get("aws_secret_access_key") or cfg.get("aws_key")
    bucket = cfg.get("s3_bucket") or cfg.get("bucket")
    region = cfg.get("aws_region", "eu-central-1")

    missing = []
    if not key_id:
        missing.append("aws_access_key_id / aws_key_id")
    if not secret:
        missing.append("aws_secret_access_key / aws_key")
    if not bucket:
        missing.append("s3_bucket / bucket")

    if missing:
        raise ValueError(
            "wifi.json is missing required keys: "
            + ", ".join(missing)
        )

    return {
        "aws_access_key_id": key_id,
        "aws_secret_access_key": secret,
        "s3_bucket": bucket,
        "aws_region": region,
    }


def sync_bucket_to_folder(cfg: dict, target_folder: str) -> int:
    """
    Run `aws s3 sync s3://bucket target_folder` with credentials
    taken from cfg via environment variables.
    """
    env = os.environ.copy()
    env["AWS_ACCESS_KEY_ID"] = cfg["aws_access_key_id"]
    env["AWS_SECRET_ACCESS_KEY"] = cfg["aws_secret_access_key"]
    env["AWS_DEFAULT_REGION"] = cfg["aws_region"]

    bucket = cfg["s3_bucket"]
    s3_url = f"s3://{bucket}"

    cmd = [
        "aws",
        "s3",
        "sync",
        s3_url,
        target_folder,
        "--only-show-errors",
    ]

    debug(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, env=env)
    return result.returncode


def main() -> int:
    mount_point = find_mount_with_wifi()
    if not mount_point:
        debug(f"No mounted filesystem containing {WIFI_JSON_NAME} found.")
        return 1

    wifi_path = os.path.join(mount_point, WIFI_JSON_NAME)

    try:
        cfg = load_config(wifi_path)
    except Exception as e:
        debug(f"Failed to load config from {wifi_path}: {e}")
        return 2

    target_folder = os.path.join(mount_point, TARGET_FOLDER_NAME)
    try:
        os.makedirs(target_folder, exist_ok=True)
        debug(f"Target folder is: {target_folder}")
    except Exception as e:
        debug(f"Failed to create target folder {target_folder}: {e}")
        return 3

    rc = sync_bucket_to_folder(cfg, target_folder)
    if rc != 0:
        debug(f"aws s3 sync failed with exit code {rc}")
    else:
        debug("Sync completed successfully.")

    return rc


if __name__ == "__main__":
    sys.exit(main())
