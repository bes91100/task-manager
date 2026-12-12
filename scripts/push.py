import os
import subprocess
import tempfile


def main():
    docker = os.environ["DOCKER"]
    username = os.environ["DOCKERHUB_USER"].strip()
    token = os.environ["DOCKERHUB_PASS"].strip()
    image_name = os.environ["IMAGE_NAME"]
    image = f'{image_name}:{os.environ["IMAGE_TAG"]}'
    latest = f"{image_name}:latest"
    if not username or not token:
        raise RuntimeError("Docker Hub credentials are empty")
    endpoint = subprocess.check_output(
        [docker, "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"],
        text=True
    ).strip()
    with tempfile.TemporaryDirectory(prefix="jenkins-docker-") as config:
        command = [docker, "--config", config, "--host", endpoint]
        subprocess.run(command + ["login", "-u", username, "--password-stdin"],
                       input=(token + "\n").encode("utf-8"), check=True)
        try:
            subprocess.run(command + ["push", image], check=True)
            subprocess.run(command + ["tag", image, latest], check=True)
            subprocess.run(command + ["push", latest], check=True)
        finally:
            subprocess.run(command + ["logout"], check=False)
    print("Docker Hub push completed successfully")


if __name__ == "__main__":
    main()
