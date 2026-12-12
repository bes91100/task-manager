
import os
import subprocess
import tempfile

docker = os.environ["DOCKER"]
username = os.environ["DOCKERHUB_USER"]
token = os.environ["DOCKERHUB_PASS"].strip()
image_name = os.environ["IMAGE_NAME"]
image_tag = os.environ["IMAGE_TAG"]

if not token:
    raise RuntimeError("Docker Hub token is empty")

image = f"{image_name}:{image_tag}"
latest = f"{image_name}:latest"

with tempfile.TemporaryDirectory(prefix="docker-auth-") as config:
    command = [docker, "--config", config]

    subprocess.run(
        command + ["login", "-u", username, "--password-stdin"],
        input=(token + "\n").encode("utf-8"),
        check=True
    )

    subprocess.run(
        command + ["push", image],
        check=True
    )

    subprocess.run(
        command + ["tag", image, latest],
        check=True
    )

    subprocess.run(
        command + ["push", latest],
        check=True
    )

print("Docker Hub push completed successfully")
