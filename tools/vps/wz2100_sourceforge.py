"""Mirror approved website APK releases to SourceForge."""

from contextlib import contextmanager
import fcntl
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
from urllib.error import URLError
from urllib.request import Request, urlopen

PUBLIC = Path("/srv/wz2100/public")
PAGE = PUBLIC / "download/index.html"
APK = PUBLIC / "downloads/warzone/warzone2100-andriod.apk"
FEED = APK.with_name("latest.json")
DEPLOYMENT_LOCK = Path("/root/warzone-update-backups/deployment.lock")
STATE = Path("/var/lib/wz2100-sourceforge")
CHECKPOINT = STATE / "mirror.json"
SF_HOST = "frs.sourceforge.net"
SF_REMOTE = f"punkech@{SF_HOST}"
SF_PROJECT = "warzone2100-andriod"
SF_DIR = f"/home/frs/project/{SF_PROJECT}"
SF_FILES = f"https://sourceforge.net/projects/{SF_PROJECT}/files"
VERSION = r"[0-9]{1,4}(?:\.[0-9]{1,4}){1,3}"
MIRROR_LINK = re.compile(
    rf'(<a data-sourceforge-download href="){re.escape(SF_FILES)}/{VERSION}/'
    rf'Warzone-2100-Android-{VERSION}\.apk/download(")'
)
SSH_OPTIONS = [
    "-F", "/dev/null", "-i", str(STATE / "sourceforge_ed25519"),
    "-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes",
    "-o", "StrictHostKeyChecking=yes", "-o", "HostKeyAlgorithms=ssh-ed25519",
    "-o", f"UserKnownHostsFile={STATE / 'known_hosts'}",
    "-o", "ConnectTimeout=15", "-o", "ServerAliveInterval=20",
]


@contextmanager
def release_lock():
    with DEPLOYMENT_LOCK.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        yield


def read_release():
    details = json.loads(FEED.read_bytes())
    if (details.get("schemaVersion") != 1
            or details.get("applicationId") != "com.rbabbit.warzonetowers.lab"
            or details.get("apkUrl") != f"https://wz2100.uk/downloads/warzone/{APK.name}"
            or type(details.get("versionCode")) is not int
            or not re.fullmatch(VERSION, details.get("versionName", ""))
            or type(details.get("sizeBytes")) is not int
            or not 1 <= details["sizeBytes"] <= 2 * 1024**3
            or not re.fullmatch("[a-f0-9]{64}", details.get("sha256", ""))):
        raise ValueError("Invalid approved release metadata")
    return {field: details[field] for field in ("versionCode", "versionName", "sizeBytes", "sha256")}


def atomic_write(path, content, mode):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        pending = Path(temporary.name)
        try:
            temporary.write(content)
            temporary.flush()
            os.fchmod(temporary.fileno(), mode)
            os.fsync(temporary.fileno())
            os.replace(pending, path)
        finally:
            pending.unlink(missing_ok=True)


def record(release, stage):
    atomic_write(CHECKPOINT, (json.dumps({**release, "stage": stage}) + "\n").encode(), 0o600)


def upload(release, version, filename):
    snapshot = STATE / "upload.apk"
    snapshot.unlink(missing_ok=True)
    try:
        with release_lock():
            if read_release() != release:
                return False
            with APK.open("rb") as approved, snapshot.open("xb") as copy:
                if os.fstat(approved.fileno()).st_size != release["sizeBytes"]:
                    raise ValueError("The VPS APK size differs from its approved feed")
                shutil.copyfileobj(approved, copy, length=4 * 1024 * 1024)
        with snapshot.open("rb") as copy:
            if file_digest(copy, "sha256").hexdigest() != release["sha256"]:
                raise ValueError("The VPS APK SHA-256 differs from its approved feed")

        folder = f"{SF_DIR}/{version}"
        subprocess.run(["sftp", *SSH_OPTIONS, "-b", "-", SF_REMOTE],
                       input=f"-mkdir {folder}\ncd {folder}\n", text=True, check=True)
        target = f"{SF_REMOTE}:{folder}/{filename}"
        rsync = ["rsync", "--timeout=120", "--no-motd", "-e", shlex.join(["ssh", *SSH_OPTIONS])]
        subprocess.run([*rsync, "--ignore-existing", "--partial-dir=.rsync-partial",
                        "--perms", "--chmod=F644", str(snapshot), target], check=True)
        # Check an existing or newly uploaded file before it becomes the website download.
        comparison = subprocess.run(
            [*rsync, "--checksum", "--dry-run", "--out-format=%i", str(snapshot), target],
            check=True, text=True, stdout=subprocess.PIPE,
        )
        if comparison.stdout.strip():
            raise ValueError(f"SourceForge already has different content for version {version}")
    finally:
        snapshot.unlink(missing_ok=True)
    return True


def mirror_ready(version, filename, size):
    path = f"/project/{SF_PROJECT}/{version}/{filename}"
    for host in ("downloads.sourceforge.net", "netix.dl.sourceforge.net", "pilotfiber.dl.sourceforge.net"):
        request = Request(f"https://{host}{path}", headers={
            "Range": "bytes=0-3",
            "Accept-Encoding": "identity",
            "User-Agent": "WZ2100 release mirror",
        })
        try:
            with urlopen(request, timeout=12) as response:
                if not response.url.startswith("https://"):
                    continue
                if response.status == 206:
                    size_matches = response.headers.get("Content-Range") == f"bytes 0-3/{size}"
                else:
                    size_matches = response.status == 200 and response.headers.get("Content-Length") == str(size)
                if size_matches and response.read(4) == b"PK\x03\x04":
                    return True
        except (OSError, URLError):
            continue
    return False


def publish_link(release, version, filename):
    url = f"{SF_FILES}/{version}/{filename}/download"
    with release_lock():
        if read_release() != release:
            return
        original = PAGE.read_bytes()
        updated, changes = MIRROR_LINK.subn(
            lambda match: f"{match[1]}{url}{match[2]}", original.decode("utf-8")
        )
        if changes != 1:
            raise ValueError("Expected one SourceForge download link on the website")
        if original != updated.encode("utf-8"):
            atomic_write(PAGE, updated.encode("utf-8"), PAGE.stat().st_mode & 0o777)
        record(release, "linked")
        print(f"SourceForge {version} is available and the download page points to it", flush=True)


def main():
    with release_lock():
        release = read_release()
    checkpoint = json.loads(CHECKPOINT.read_bytes())
    if release["versionCode"] < checkpoint["versionCode"]:
        return
    if release["versionCode"] == checkpoint["versionCode"]:
        if any(checkpoint.get(field) != value for field, value in release.items()):
            raise ValueError("Use a new version code for a different approved APK")
        if checkpoint["stage"] == "linked":
            return

    version = release["versionName"]
    filename = f"Warzone-2100-Android-{version}.apk"
    if release["versionCode"] > checkpoint["versionCode"]:
        if not upload(release, version, filename):
            return
        record(release, "uploaded")
    if mirror_ready(version, filename, release["sizeBytes"]):
        publish_link(release, version, filename)
    else:
        print(f"SourceForge {version} uploaded. Waiting for a public mirror.", flush=True)


if __name__ == "__main__":
    main()
