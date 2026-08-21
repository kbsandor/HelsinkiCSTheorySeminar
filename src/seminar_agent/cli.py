from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import ConfigError, credential_from_env, load_toml, validate_config
from .dashboard import render_dashboard
from .mail import build_announcement_message, write_message
from .models import TalkError, load_talks
from .operations import build_plan, render_plan
from .slack import SlackClient, SlackError
from .website import fetch, render_future_fragment, replace_generated_region, unified_diff, write_snapshot


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="seminar-agent")
    sub = root.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate-config", help="validate deployment configuration")
    validate.add_argument("path")
    validate.add_argument("--allow-placeholders", action="store_true")

    talks = sub.add_parser("validate-talks", help="validate talk-state TOML")
    talks.add_argument("path")

    plan = sub.add_parser("plan", help="report what should be discussed next")
    plan.add_argument("--talks", required=True)

    dashboard = sub.add_parser("dashboard", help="generate the private organizer dashboard")
    dashboard.add_argument("--talks", required=True)
    dashboard.add_argument("--output", required=True)

    mail = sub.add_parser("render-mail", help="generate a Thunderbird-ready .eml and .ics")
    mail.add_argument("--talk", required=True)
    mail.add_argument("--config", default="config/config.example.toml")
    mail.add_argument("--template", default="templates/announcement.txt")
    mail.add_argument("--output-dir", required=True)

    web = sub.add_parser("website-diff", help="create a local diff for the generated webpage region")
    web.add_argument("--talks", required=True)
    source = web.add_mutually_exclusive_group(required=True)
    source.add_argument("--source-file")
    source.add_argument("--source-url")
    web.add_argument("--diff-output", required=True)
    web.add_argument("--snapshot-output")

    slack = sub.add_parser("slack-check", help="perform read-only Slack authentication and List checks")
    slack.add_argument("--config", default="config/config.toml")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "validate-config":
            errors = validate_config(load_toml(args.path), allow_placeholders=args.allow_placeholders)
            if errors:
                print("Configuration is not ready:")
                for error in errors:
                    print(f"- {error}")
                return 1
            print("Configuration is valid.")
            return 0

        if args.command == "validate-talks":
            loaded = load_talks(args.path)
            print(f"Validated {len(loaded)} talk record(s).")
            return 0

        if args.command == "plan":
            print(render_plan(build_plan(load_talks(args.talks))), end="")
            return 0

        if args.command == "dashboard":
            target = Path(args.output)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(render_dashboard(load_talks(args.talks)), encoding="utf-8")
            print(f"Wrote private dashboard: {target}")
            return 0

        if args.command == "render-mail":
            talk_list = load_talks(args.talk)
            if len(talk_list) != 1:
                raise TalkError("render-mail requires exactly one talk")
            config = load_toml(args.config)
            template = Path(args.template).read_text(encoding="utf-8")
            message = build_announcement_message(
                talk_list[0], sender=config["email"]["sender"], recipient=config["email"]["mailing_list"], template=template
            )
            output = Path(args.output_dir)
            eml = write_message(message, output / f"{talk_list[0].talk_id}.eml")
            ics = output / f"{talk_list[0].talk_id}.ics"
            from .calendar import render_ics
            ics.write_text(render_ics(talk_list[0]), encoding="utf-8", newline="")
            print(f"Wrote {eml} and {ics}")
            return 0

        if args.command == "website-diff":
            source_text = Path(args.source_file).read_text(encoding="utf-8") if args.source_file else fetch(args.source_url)
            if args.snapshot_output:
                write_snapshot(source_text, args.snapshot_output)
            fragment = render_future_fragment(load_talks(args.talks))
            proposed = replace_generated_region(source_text, fragment)
            diff = unified_diff(source_text, proposed, source_name=args.source_file or args.source_url)
            Path(args.diff_output).write_text(diff, encoding="utf-8")
            print(f"Wrote local website diff: {args.diff_output}")
            return 0

        if args.command == "slack-check":
            config = load_toml(args.config)
            errors = validate_config(config)
            if errors:
                raise ConfigError("; ".join(errors))
            result = SlackClient(credential_from_env(config)).check_readonly(config["slack"]["list_id"])
            print(
                f"Slack connection works for workspace {result.workspace}; "
                f"List has {result.item_count} item(s) and columns: {', '.join(result.columns)}."
            )
            return 0
    except (ConfigError, TalkError, SlackError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
