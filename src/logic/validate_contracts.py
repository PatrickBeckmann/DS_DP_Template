"""Validate the data product contracts against their published standards.

Checks every contract in contracts/:
  * ODPS (kind: DataProduct)   against the ODPS v0.9.0 JSON Schema
  * ODCS (kind: DataContract)  against the ODCS v3.0.1 JSON Schema
  * OpenAPI (openapi: 3.x)     against the OpenAPI specification

Schemas are downloaded from pinned release tags, so a change in a newer
standard release cannot silently change the result. For offline runs pass
--schema-dir with a directory that holds the same files.

Exit codes: 0 all valid, 1 validation errors, 2 setup problem.
"""

import argparse
import json
import sys
import urllib.request
from pathlib import Path

import yaml
from jsonschema import Draft201909Validator

ROOT = Path(__file__).resolve().parents[2]
CONTRACTS = ROOT / "contracts"

# Pinned to the versions the contracts declare. Do not point these at "latest".
SCHEMA_SOURCES = {
    "odps-v0.9.0.schema.json": "https://raw.githubusercontent.com/bitol-io/open-data-product-standard/v0.9.0/schema/odps-json-schema-v0.9.0.json",
    "odcs-v3.0.1.schema.json": "https://raw.githubusercontent.com/bitol-io/open-data-contract-standard/v3.0.1/schema/odcs-json-schema-v3.0.1.json",
}


def fetch_schemas(target: Path) -> None:
    """Download the pinned schemas into ``target`` (used when no local copy is given)."""
    target.mkdir(parents=True, exist_ok=True)
    for name, url in SCHEMA_SOURCES.items():
        with urllib.request.urlopen(url, timeout=30) as response:  # noqa: S310 - fixed https URLs
            (target / name).write_bytes(response.read())


def load_schema(schema_dir: Path, name: str) -> dict:
    return json.loads((schema_dir / name).read_text(encoding="utf-8"))


def artifact_type(document: dict) -> tuple[str, str] | None:
    """Return (artifact, schema file name) or None if the document is not a known type."""
    if document.get("kind") == "DataProduct":
        return "ODPS", "odps-v0.9.0.schema.json"
    if document.get("kind") == "DataContract":
        return "ODCS", "odcs-v3.0.1.schema.json"
    if "openapi" in document:
        return "OpenAPI", ""
    return None


def validate_file(path: Path, schema_dir: Path) -> list[str]:
    """Return a list of human-readable errors for one file."""
    try:
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        return [f"invalid YAML: {error}"]
    if not isinstance(document, dict):
        return ["top level must be a mapping"]

    kind = artifact_type(document)
    if kind is None:
        return ["unknown artifact: expected kind DataProduct, kind DataContract or an openapi 3.x document"]
    artifact, schema_name = kind

    if artifact == "OpenAPI":
        try:
            from openapi_spec_validator import validate  # imported here so ODPS/ODCS runs need no extra package
        except ImportError:
            return ["openapi-spec-validator is not installed"]
        try:
            validate(document)
        except Exception as error:  # the library raises several exception types
            return [f"OpenAPI: {str(error).splitlines()[0]}"]
        return []

    validator = Draft201909Validator(load_schema(schema_dir, schema_name))
    errors = []
    for error in sorted(validator.iter_errors(document), key=lambda e: list(e.absolute_path)):
        location = "/".join(str(part) for part in error.absolute_path) or "(root)"
        errors.append(f"{artifact} {location}: {error.message}")
    return errors


def contract_files() -> list[Path]:
    """All YAML files under contracts/, sorted for stable output."""
    return sorted([*CONTRACTS.rglob("*.yaml"), *CONTRACTS.rglob("*.yml")])


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--schema-dir", type=Path, help="use local schema files instead of downloading")
    args = parser.parse_args(argv[1:])

    try:
        schema_dir = args.schema_dir or ROOT / ".schema-cache"
        if args.schema_dir is None:
            fetch_schemas(schema_dir)
    except OSError as error:
        print(f"Could not load the standard schemas: {error}", file=sys.stderr)
        return 2

    files = contract_files()
    if not files:
        print("No contracts found under contracts/", file=sys.stderr)
        return 2

    failed = 0
    for path in files:
        errors = validate_file(path, schema_dir)
        relative = path.relative_to(ROOT).as_posix()
        if errors:
            failed += 1
            print(f"FAIL {relative}")
            for error in errors:
                print(f"    - {error}")
        else:
            print(f"OK   {relative}")
    print(f"\n{len(files) - failed} of {len(files)} contracts valid")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
