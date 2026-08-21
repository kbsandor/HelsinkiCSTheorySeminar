from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import Any


class ConfigError(ValueError):
    pass


REQUIRED_SECTIONS = ("slack", "website", "email", "policies", "paths")


def load_toml(path: str | Path) -> dict[str, Any]:
    source = Path(path)
    try:
        with source.open("rb") as handle:
            return tomllib.load(handle)
    except FileNotFoundError as exc:
        raise ConfigError(f"Configuration file not found: {source}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"Invalid TOML in {source}: {exc}") from exc


def validate_config(config: dict[str, Any], *, allow_placeholders: bool = False) -> list[str]:
    errors: list[str] = []
    if config.get("version") != 1:
        errors.append("version must be 1")
    for section in REQUIRED_SECTIONS:
        if not isinstance(config.get(section), dict):
            errors.append(f"missing [{section}] section")

    if errors:
        return errors

    if config["email"].get("backend") != "eml":
        errors.append("the pilot supports only email.backend = 'eml'")
    if config["policies"].get("timezone") != "Europe/Helsinki":
        errors.append("policies.timezone must be Europe/Helsinki for the initial deployment")

    required_values = {
        "slack.channel": config["slack"].get("channel"),
        "slack.list_id": config["slack"].get("list_id"),
        "slack.credential_env": config["slack"].get("credential_env"),
        "website.public_url": config["website"].get("public_url"),
        "email.sender": config["email"].get("sender"),
        "email.mailing_list": config["email"].get("mailing_list"),
    }
    for name, value in required_values.items():
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{name} must be a non-empty string")
        elif not allow_placeholders and value.startswith("<"):
            errors.append(f"{name} still contains an installation placeholder")
    return errors


def credential_from_env(config: dict[str, Any]) -> str:
    variable = str(config["slack"].get("credential_env", "SEMINAR_SLACK_TOKEN"))
    token = os.environ.get(variable)
    if not token:
        raise ConfigError(f"Set {variable} in the environment; never put the Slack token in TOML")
    return token
