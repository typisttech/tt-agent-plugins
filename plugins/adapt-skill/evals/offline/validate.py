"""Validate a manifest offline against the bundled Agent Plugins 1.0.0 schema only."""

import hashlib
import json
import re
import sys
from pathlib import Path

SHA256 = "0a4aad95ce337878ad38802ebf0daa3fde76abe3f65400c86bcbb1ec0b3ab883"


def check(value, rule, path):
    # The digest below pins the exact set of schema keywords handled here.
    if "const" in rule:
        if value != rule["const"]:
            raise ValueError(f"{path} must equal {rule['const']}")
        return
    kind = rule["type"]
    if not isinstance(value, {"object": dict, "array": list, "string": str}[kind]):
        raise TypeError(f"{path} must be a JSON {kind}")
    if kind == "object":
        for key in rule.get("required", []):
            if key not in value:
                raise ValueError(f"{path} requires {key}")
        for key, item in value.items():
            child = rule.get("properties", {}).get(
                key, rule.get("additionalProperties", True)
            )
            if child is False:
                raise ValueError(f"{path}.{key} is not allowed")
            if child is not True:
                check(item, child, f"{path}.{key}")
    elif kind == "array":
        for index, item in enumerate(value):
            check(item, rule["items"], f"{path}[{index}]")
    elif (
        not rule.get("minLength", 0) <= len(value) <= rule.get("maxLength", len(value))
    ):
        raise ValueError(f"{path} has invalid length")
    elif "pattern" in rule and not re.fullmatch(rule["pattern"], value):
        raise ValueError(f"{path} must match {rule['pattern']}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 validate.py PATH_TO_PLUGIN_JSON")
    schema = Path(__file__).with_name("plugin.schema.json").read_bytes()
    if hashlib.sha256(schema).hexdigest() != SHA256:
        sys.exit("Unexpected schema digest. Cannot validate this schema.")
    try:
        check(json.loads(Path(sys.argv[1]).read_bytes()), json.loads(schema), "$")
    except (TypeError, ValueError, OSError) as error:
        sys.exit(str(error))
    print("Manifest passes Agent Plugins 1.0.0 schema validation.")
