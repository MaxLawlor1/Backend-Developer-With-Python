import argparse
import getpass
import json
import subprocess
import sys
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple
from urllib.parse import urljoin


@dataclass
class TestResults:
    passed: int = 0
    failed: int = 0
    skipped: int = 0


class CurlClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/") + "/"

    @staticmethod
    def _config_value(value: str) -> str:
        escaped = (
            value.replace("\\", "\\\\")
            .replace('"', '\\"')
            .replace("\r", "\\r")
            .replace("\n", "\\n")
        )
        return f'"{escaped}"'

    def request(
        self,
        method: str,
        path: str,
        token: Optional[str] = None,
        body: Optional[Dict[str, Any]] = None,
    ) -> Tuple[int, str, Optional[Dict[str, Any]]]:
        config = [
            f"url = {self._config_value(urljoin(self.base_url, path.lstrip('/')))}",
            f"request = {self._config_value(method)}",
            "silent",
            "show-error",
            f"write-out = {self._config_value(chr(10) + '%{http_code}')}",
        ]
        if token:
            config.append(
                f"header = {self._config_value('Authorization: Bearer ' + token)}"
            )
        if body is not None:
            config.append(
                f"data-binary = {self._config_value(json.dumps(body))}"
            )
            config.append(f"header = {self._config_value('Content-Type: application/json')}")

        result = subprocess.run(
            ["curl.exe", "--config", "-"],
            input="\n".join(config) + "\n",
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "curl request failed")

        try:
            response_text, status_text = result.stdout.rsplit("\n", 1)
            status_code = int(status_text)
        except (ValueError, TypeError) as error:
            raise RuntimeError("Could not read the HTTP status from curl output") from error

        try:
            parsed_response = json.loads(response_text)
            response_json = (
                parsed_response if isinstance(parsed_response, dict) else None
            )
        except json.JSONDecodeError:
            response_json = None

        return status_code, response_text, response_json


def check(
    results: TestResults,
    client: CurlClient,
    name: str,
    method: str,
    path: str,
    expected_status: int,
    token: Optional[str] = None,
    body: Optional[Dict[str, Any]] = None,
    drinks_array: bool = False,
) -> Tuple[bool, Optional[Dict[str, Any]]]:
    try:
        status, response_text, response_json = client.request(
            method, path, token=token, body=body
        )
    except (OSError, RuntimeError) as error:
        results.failed += 1
        print(f"FAIL {name}: {error}")
        return False, None

    valid = status == expected_status
    if drinks_array:
        valid = (
            valid
            and response_json is not None
            and isinstance(response_json.get("drinks"), list)
        )

    if valid:
        results.passed += 1
        print(f"PASS {name} (HTTP {status})")
    else:
        results.failed += 1
        print(f"FAIL {name}: expected HTTP {expected_status}, got HTTP {status}")
        if drinks_array and status == expected_status:
            print("  Expected the JSON response to contain a drinks array.")
        if response_text:
            print(f"  Response: {response_text}")

    return valid, response_json


def run_public_tests(client: CurlClient, results: TestResults) -> None:
    print("\nPublic endpoints")
    check(results, client, "GET /drinks", "GET", "/drinks", 200, drinks_array=True)

    print("\nRequests without credentials")
    check(results, client, "GET /drinks-detail", "GET", "/drinks-detail", 401)
    check(results, client, "POST /drinks", "POST", "/drinks", 401)
    check(results, client, "PATCH /drinks/1", "PATCH", "/drinks/1", 401)
    check(results, client, "DELETE /drinks/1", "DELETE", "/drinks/1", 401)


def run_barista_tests(
    client: CurlClient, results: TestResults, token: str
) -> None:
    print("\nBarista endpoints")
    check(
        results, client, "GET /drinks as barista", "GET", "/drinks", 200,
        token=token, drinks_array=True,
    )
    check(
        results, client, "GET /drinks-detail as barista",
        "GET", "/drinks-detail", 200, token=token,
    )
    check(
        results, client, "POST /drinks as barista", "POST", "/drinks", 403,
        token=token,
    )
    check(
        results, client, "PATCH /drinks/1 as barista",
        "PATCH", "/drinks/1", 403, token=token,
    )
    check(
        results, client, "DELETE /drinks/1 as barista",
        "DELETE", "/drinks/1", 403, token=token,
    )


def run_manager_tests(
    client: CurlClient,
    results: TestResults,
    token: str,
    assume_yes: bool,
) -> None:
    print("\nManager endpoints")
    check(
        results, client, "GET /drinks as manager", "GET", "/drinks", 200,
        token=token, drinks_array=True,
    )
    check(
        results, client, "GET /drinks-detail as manager",
        "GET", "/drinks-detail", 200, token=token, drinks_array=True,
    )
    check(
        results,
        client,
        "POST /drinks as manager",
        "POST",
        "/drinks",
        200,
        token=token,
        body={
            "title": "Water3",
            "recipe": {"name": "Water", "color": "blue", "parts": 1},
        },
    )
    check(
        results,
        client,
        "PATCH /drinks/1 as manager",
        "PATCH",
        "/drinks/1",
        200,
        token=token,
        body={"title": "Water5"},
        drinks_array=True,
    )

    if not assume_yes:
        answer = input(
            "\nThe collection deletes drink ID 1. Continue with DELETE /drinks/1? [y/N] "
        )
        if answer.strip().lower() not in ("y", "yes"):
            results.skipped += 1
            print("SKIP DELETE /drinks/1 as manager")
            return

    check(
        results,
        client,
        "DELETE /drinks/1 as manager",
        "DELETE",
        "/drinks/1",
        200,
        token=token,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the coffee shop API Postman collection using curl."
    )
    parser.add_argument(
        "--base-url",
        default="http://localhost:5000",
        help="API base URL (default: http://localhost:5000)",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="run the collection's DELETE /drinks/1 request without prompting",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    barista_token = getpass.getpass("Barista JWT (input hidden): ").strip()
    manager_token = getpass.getpass("Manager JWT (input hidden): ").strip()
    if not barista_token or not manager_token:
        print("Both JWTs are required.", file=sys.stderr)
        return 2

    results = TestResults()
    client = CurlClient(args.base_url)
    run_public_tests(client, results)
    run_barista_tests(client, results, barista_token)
    run_manager_tests(client, results, manager_token, args.yes)

    print(
        f"\nResults: {results.passed} passed, {results.failed} failed, "
        f"{results.skipped} skipped"
    )
    return 1 if results.failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
