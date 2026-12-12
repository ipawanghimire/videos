#!/usr/bin/env python3
"""
YouTube Shorts 2-per-day Scheduler & Batch Uploader (tracked in schedule.json).

Schedules Shorts directly into YouTube Studio (no API needed) using a persistent
schedule ledger (`schedule.json`) so you can schedule one video at a time or
batch-schedule an entire week of videos on the weekend.

Default cadence: 2 videos/day — 10:00 (Morning) and 19:00 (Evening) local time.
If today's morning slot is already taken (or passed), the next video automatically
takes today's evening slot, then tomorrow morning, tomorrow evening, etc.

Examples:
  # Check current schedule & next open slots
  .venv/bin/python scripts/schedule_shorts.py status

  # Preview next 14 open slots (1 full week)
  .venv/bin/python scripts/schedule_shorts.py next --count 14

  # Schedule one video into the next open slot
  .venv/bin/python scripts/schedule_shorts.py add --slug wake-up-rich-demo
  .venv/bin/python scripts/schedule_shorts.py add --meta projects/my-short/upload.json

  # Preview a weekend batch schedule without uploading
  .venv/bin/python scripts/schedule_shorts.py batch --all-ready --dry-run

  # Batch-schedule all ready unscheduled videos across the week (one Chrome session!)
  .venv/bin/python scripts/schedule_shorts.py batch --all-ready

  # Batch-schedule specific slugs starting Monday
  .venv/bin/python scripts/schedule_shorts.py batch vid1 vid2 vid3 --start-date 2026-12-14

  # Change your 2 daily slot times
  .venv/bin/python scripts/schedule_shorts.py config --slots 09:30,18:30
"""

from __future__ import annotations

import argparse
from datetime import date, datetime, time as dt_time, timedelta
import json
from pathlib import Path
import sys
import time
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = SCRIPTS_DIR.parent
DEFAULT_SCHEDULE_FILE = WORKSPACE_ROOT / "schedule.json"
DEFAULT_CHANNEL_URL = "https://studio.youtube.com/channel/UCtT6FYsh76L-BdkaN_i4z5g"
DEFAULT_SLOTS = ["10:00", "19:00"]

sys.path.insert(0, str(SCRIPTS_DIR))
import upload_youtube_short as yt  # noqa: E402


def default_ledger() -> dict[str, Any]:
    return {
        "channel_url": DEFAULT_CHANNEL_URL,
        "slots_per_day": list(DEFAULT_SLOTS),
        "min_lead_minutes": 30,
        "entries": [],
    }


def load_ledger(path: Path) -> dict[str, Any]:
    if not path.exists():
        return default_ledger()
    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("channel_url", DEFAULT_CHANNEL_URL)
    data.setdefault("slots_per_day", list(DEFAULT_SLOTS))
    data.setdefault("min_lead_minutes", 30)
    data.setdefault("entries", [])
    return data


def save_ledger(path: Path, ledger: dict[str, Any]) -> None:
    # Keep entries sorted chronologically by slot
    ledger["entries"] = sorted(ledger.get("entries", []), key=lambda e: e.get("slot", ""))
    path.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def parse_hhmm(hhmm: str) -> dt_time:
    parts = hhmm.strip().split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid slot time {hhmm!r}; expected HH:MM (24-hour), e.g. '10:00' or '19:00'.")
    hour, minute = int(parts[0]), int(parts[1])
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(f"Out-of-range slot time {hhmm!r}.")
    if minute % 15 != 0:
        print(
            f"[warn] Slot {hhmm} is not on a 15-minute boundary; YouTube Studio works best with :00, :15, :30, :45.",
            file=sys.stderr,
        )
    return dt_time(hour=hour, minute=minute)


def slot_label(index: int, total: int, hhmm: str) -> str:
    hour = int(hhmm.split(":")[0])
    if hour < 12:
        period = "Morning"
    elif hour < 17:
        period = "Afternoon"
    else:
        period = "Evening"
    return f"Slot {index + 1}/{total} ({period})"


def occupied_slots(ledger: dict[str, Any]) -> set[str]:
    return {
        e["slot"]
        for e in ledger.get("entries", [])
        if e.get("status") in ("scheduled", "published", "queued") and e.get("slot")
    }


def already_tracked_videos(ledger: dict[str, Any]) -> set[str]:
    tracked: set[str] = set()
    for e in ledger.get("entries", []):
        if e.get("status") in ("scheduled", "published"):
            if e.get("slug"):
                tracked.add(str(e["slug"]))
            if e.get("video"):
                tracked.add(str(Path(e["video"]).name))
    return tracked


def find_next_slots(
    ledger: dict[str, Any],
    count: int = 1,
    start_date_str: str | None = None,
    now: datetime | None = None,
) -> list[tuple[datetime, str]]:
    """Return the next `count` available (datetime, slot_label) tuples."""
    now = now or datetime.now()
    lead = timedelta(minutes=int(ledger.get("min_lead_minutes", 30)))
    earliest = now + lead
    slots_raw = sorted(ledger.get("slots_per_day") or DEFAULT_SLOTS)
    parsed_slots = [(s, parse_hhmm(s)) for s in slots_raw]
    taken = occupied_slots(ledger)

    if start_date_str:
        cur_day = date.fromisoformat(start_date_str)
    else:
        cur_day = now.date()

    results: list[tuple[datetime, str]] = []
    # Scan up to 365 days ahead
    for day_offset in range(365):
        d = cur_day + timedelta(days=day_offset)
        for idx, (hhmm, t) in enumerate(parsed_slots):
            candidate = datetime.combine(d, t)
            if candidate < earliest:
                continue
            slot_key = candidate.strftime("%Y-%m-%dT%H:%M")
            if slot_key in taken:
                continue
            results.append((candidate, slot_label(idx, len(parsed_slots), hhmm)))
            taken.add(slot_key)
            if len(results) >= count:
                return results

    raise RuntimeError("Could not find enough available schedule slots within 365 days.")


def resolve_item(
    target: str | None = None,
    meta_path: str | None = None,
    video: str | None = None,
    title: str | None = None,
    description: str | None = None,
    tags: str | None = None,
    made_for_kids: bool | None = None,
    channel_url: str | None = None,
) -> dict[str, Any]:
    """Resolve a target slug, upload.json path, or explicit CLI args into an upload payload."""
    resolved_meta: Path | None = None
    slug: str | None = None

    if meta_path:
        resolved_meta = Path(meta_path).expanduser()
        if not resolved_meta.is_absolute():
            resolved_meta = (WORKSPACE_ROOT / resolved_meta).resolve()
    elif target:
        p = Path(target).expanduser()
        if p.exists() and p.suffix == ".json":
            resolved_meta = p.resolve()
        elif (WORKSPACE_ROOT / target).exists() and target.endswith(".json"):
            resolved_meta = (WORKSPACE_ROOT / target).resolve()
        elif (WORKSPACE_ROOT / "projects" / target / "upload.json").exists():
            resolved_meta = (WORKSPACE_ROOT / "projects" / target / "upload.json").resolve()
            slug = target
        elif (WORKSPACE_ROOT / "exports" / f"{target}.upload.json").exists():
            resolved_meta = (WORKSPACE_ROOT / "exports" / f"{target}.upload.json").resolve()
            slug = target
        elif p.exists() and p.suffix == ".mp4":
            video = str(p.resolve())
            slug = p.stem
        elif (WORKSPACE_ROOT / "exports" / f"{target}.mp4").exists():
            video = str((WORKSPACE_ROOT / "exports" / f"{target}.mp4").resolve())
            slug = target
        else:
            raise FileNotFoundError(
                f"Could not resolve {target!r} to an upload.json or .mp4 file. "
                "Create projects/<slug>/upload.json or pass --video + --title."
            )

    meta: dict[str, Any] = {}
    if resolved_meta:
        if not resolved_meta.exists():
            raise FileNotFoundError(f"Metadata file not found: {resolved_meta}")
        meta = json.loads(resolved_meta.read_text(encoding="utf-8"))
        if not slug:
            slug = (
                resolved_meta.parent.name
                if resolved_meta.name == "upload.json"
                else resolved_meta.name.replace(".upload.json", "")
            )

    raw_video = video or meta.get("video")
    if not raw_video:
        raise ValueError(f"No video path found for {target or resolved_meta or 'item'}.")
    vid_path = Path(raw_video).expanduser()
    if not vid_path.is_absolute():
        vid_path = (WORKSPACE_ROOT / vid_path).resolve()

    if not slug:
        slug = vid_path.stem

    final_title = title if title is not None else meta.get("title") or slug.replace("-", " ").title()
    final_desc = description if description is not None else meta.get("description", "")
    raw_tags = tags if tags is not None else meta.get("tags", [])
    if isinstance(raw_tags, str):
        final_tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
    else:
        final_tags = [str(t).strip() for t in (raw_tags or []) if str(t).strip()]

    final_mfk = made_for_kids if made_for_kids is not None else bool(meta.get("made_for_kids", False))
    final_channel = channel_url or meta.get("channel_url") or DEFAULT_CHANNEL_URL

    try:
        rel_video = str(vid_path.relative_to(WORKSPACE_ROOT))
    except ValueError:
        rel_video = str(vid_path)

    return {
        "slug": slug,
        "meta_path": str(resolved_meta) if resolved_meta else None,
        "video_path": vid_path,
        "video_rel": rel_video,
        "title": final_title[:100].rstrip(),
        "description": final_desc[:5000],
        "tags": final_tags,
        "made_for_kids": final_mfk,
        "channel_url": final_channel,
    }


def discover_ready_items(ledger: dict[str, Any], include_tracked: bool = False) -> list[dict[str, Any]]:
    """Find all projects/*/upload.json and exports/*.upload.json not yet scheduled/published."""
    tracked = set() if include_tracked else already_tracked_videos(ledger)
    candidates: list[Path] = []
    projects_dir = WORKSPACE_ROOT / "projects"
    if projects_dir.exists():
        candidates.extend(sorted(projects_dir.glob("*/upload.json")))
    exports_dir = WORKSPACE_ROOT / "exports"
    if exports_dir.exists():
        candidates.extend(sorted(exports_dir.glob("*.upload.json")))

    items: list[dict[str, Any]] = []
    for meta_file in candidates:
        item = resolve_item(meta_path=str(meta_file), channel_url=ledger.get("channel_url"))
        if item["slug"] in tracked or item["video_path"].name in tracked:
            continue
        if not item["video_path"].exists():
            print(f"[skip] {item['slug']}: video file missing ({item['video_path']})", file=sys.stderr)
            continue
        items.append(item)
    return items


def execute_schedule_batch(
    ledger: dict[str, Any],
    ledger_path: Path,
    plan: list[tuple[dict[str, Any], datetime, str]],
    profile_dir: Path,
    cdp_url: str | None,
    headless: bool,
    review: bool,
    wait_for_checks: bool,
    dry_run: bool,
) -> int:
    if not plan:
        print("Nothing to schedule.")
        return 0

    print("\n=== Planned Schedule ===")
    for idx, (item, dt, label) in enumerate(plan, 1):
        day_name = dt.strftime("%a")
        print(
            f"  {idx:2d}. {dt.strftime('%Y-%m-%d')} ({day_name}) {dt.strftime('%H:%M')}  "
            f"[{label}]  {item['slug']} -> {item['title']}"
        )

    if dry_run:
        print("\n[dry-run] No videos uploaded and schedule.json was not modified.")
        return 0

    # Pre-flight ffprobe check on every video BEFORE opening Chrome
    for item, _, _ in plan:
        info = yt.probe_video(item["video_path"])
        print(f"[preflight] {item['video_path'].name} -> {json.dumps(info)}", flush=True)
        if info.get("is_vertical_or_square") is False:
            print(f"[warn] {item['slug']} is landscape ({info.get('width')}x{info.get('height')}).", file=sys.stderr)
        if info.get("is_short_duration") is False:
            print(f"[warn] {item['slug']} is {info.get('duration')}s (> 180s).", file=sys.stderr)

    from playwright.sync_api import sync_playwright

    channel_url = ledger.get("channel_url") or DEFAULT_CHANNEL_URL
    failures = 0

    with sync_playwright() as pw:
        handle, page, is_cdp = yt.open_browser(pw, profile_dir, cdp_url, headless=headless)
        try:
            yt.wait_for_studio_logged_in(page, interactive=not headless, studio_url=channel_url)

            for idx, (item, dt, label) in enumerate(plan, 1):
                schedule_str = dt.strftime("%Y-%m-%d %H:%M")
                slot_key = dt.strftime("%Y-%m-%dT%H:%M")
                print(
                    f"\n--- [{idx}/{len(plan)}] Scheduling {item['slug']} for {schedule_str} ({label}) ---",
                    flush=True,
                )
                try:
                    # Ensure we're back on the Studio channel dashboard before each upload
                    if idx > 1:
                        page.goto(item["channel_url"] or channel_url, wait_until="domcontentloaded", timeout=60000)
                        time.sleep(2.0)

                    video_url = yt.fill_and_upload(
                        page=page,
                        video_path=item["video_path"],
                        title=item["title"],
                        description=item["description"],
                        tags=item["tags"],
                        visibility="schedule",
                        schedule=schedule_str,
                        made_for_kids=item["made_for_kids"],
                        review=review,
                        wait_for_checks=wait_for_checks,
                    )

                    entry = {
                        "slot": slot_key,
                        "date": dt.strftime("%Y-%m-%d"),
                        "time": dt.strftime("%H:%M"),
                        "day": dt.strftime("%A"),
                        "slot_label": label,
                        "slug": item["slug"],
                        "video": item["video_rel"],
                        "title": item["title"],
                        "url": video_url,
                        "status": "scheduled",
                        "recorded_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                    }
                    # Replace if same slot existed, else append
                    ledger["entries"] = [e for e in ledger["entries"] if e.get("slot") != slot_key]
                    ledger["entries"].append(entry)
                    save_ledger(ledger_path, ledger)
                    print(f"[saved] {item['slug']} -> {schedule_str} | URL: {video_url or '(check Studio)'}", flush=True)

                    # Close the share confirmation popup if open before next item
                    try:
                        close_btn = page.locator("ytcp-video-share-dialog ytcp-button#close-button").first
                        if close_btn.is_visible(timeout=1500):
                            close_btn.click()
                            time.sleep(0.5)
                    except Exception:
                        pass
                except Exception as exc:
                    failures += 1
                    print(f"[error] Failed to schedule {item['slug']}: {exc}", file=sys.stderr)
                    try:
                        shot = WORKSPACE_ROOT / "exports" / f".schedule_error_{item['slug']}.png"
                        shot.parent.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=str(shot), full_page=False)
                        print(f"[debug] Saved screenshot to {shot}", file=sys.stderr)
                    except Exception:
                        pass
        finally:
            if is_cdp:
                try:
                    page.close()
                except Exception:
                    pass
            else:
                handle.close()

    print(f"\n=== Batch Complete: {len(plan) - failures}/{len(plan)} scheduled (ledger: {ledger_path.name}) ===")
    return 1 if failures else 0


def cmd_status(args: argparse.Namespace) -> int:
    ledger_path = Path(args.schedule_file).resolve()
    ledger = load_ledger(ledger_path)
    slots = ledger.get("slots_per_day", DEFAULT_SLOTS)
    print(f"Channel:       {ledger.get('channel_url')}")
    print(f"Daily Slots:   {', '.join(slots)} ({len(slots)} videos/day, min lead {ledger.get('min_lead_minutes', 30)}m)")
    print(f"Ledger File:   {ledger_path}")

    entries = ledger.get("entries", [])
    print(f"\nTracked Videos ({len(entries)}):")
    if not entries:
        print("  (none yet)")
    else:
        for e in entries:
            status = e.get("status", "?").upper().ljust(9)
            print(
                f"  {e.get('date')} ({(e.get('day') or '')[:3]}) {e.get('time')}  [{status}]  "
                f"{e.get('slug')} — {e.get('title')}"
            )
            if e.get("url"):
                print(f"      {e['url']}")

    upcoming = find_next_slots(ledger, count=args.upcoming)
    print(f"\nNext {len(upcoming)} Open Slots:")
    for dt, label in upcoming:
        print(f"  {dt.strftime('%Y-%m-%d')} ({dt.strftime('%a')}) {dt.strftime('%H:%M')}  [{label}]")
    return 0


def cmd_next(args: argparse.Namespace) -> int:
    ledger = load_ledger(Path(args.schedule_file).resolve())
    upcoming = find_next_slots(ledger, count=args.count, start_date_str=args.start_date)
    for idx, (dt, label) in enumerate(upcoming, 1):
        print(f"{idx:2d}. {dt.strftime('%Y-%m-%d')} ({dt.strftime('%a')}) {dt.strftime('%H:%M')}  [{label}]")
    return 0


def cmd_config(args: argparse.Namespace) -> int:
    ledger_path = Path(args.schedule_file).resolve()
    ledger = load_ledger(ledger_path)
    if args.slots:
        new_slots = [s.strip() for s in args.slots.split(",") if s.strip()]
        for s in new_slots:
            parse_hhmm(s)
        ledger["slots_per_day"] = sorted(new_slots)
    if args.channel_url:
        ledger["channel_url"] = args.channel_url.strip()
    if args.min_lead_minutes is not None:
        ledger["min_lead_minutes"] = int(args.min_lead_minutes)
    save_ledger(ledger_path, ledger)
    print(f"Updated {ledger_path}:")
    print(f"  slots_per_day:    {ledger['slots_per_day']}")
    print(f"  channel_url:      {ledger['channel_url']}")
    print(f"  min_lead_minutes: {ledger['min_lead_minutes']}")
    return 0


def cmd_remove(args: argparse.Namespace) -> int:
    ledger_path = Path(args.schedule_file).resolve()
    ledger = load_ledger(ledger_path)
    before = len(ledger["entries"])
    if args.slot:
        target_slot = args.slot.strip().replace(" ", "T")
        ledger["entries"] = [e for e in ledger["entries"] if e.get("slot") != target_slot]
    elif args.slug:
        ledger["entries"] = [e for e in ledger["entries"] if e.get("slug") != args.slug]
    else:
        print("Provide --slot YYYY-MM-DDTHH:MM or --slug <slug>.", file=sys.stderr)
        return 2
    removed = before - len(ledger["entries"])
    save_ledger(ledger_path, ledger)
    print(f"Removed {removed} entry(s) from {ledger_path.name}.")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    ledger_path = Path(args.schedule_file).resolve()
    ledger = load_ledger(ledger_path)
    item = resolve_item(
        target=args.slug,
        meta_path=args.meta,
        video=args.video,
        title=args.title,
        description=args.description,
        tags=args.tags,
        made_for_kids=args.made_for_kids,
        channel_url=args.channel_url or ledger.get("channel_url"),
    )

    tracked = already_tracked_videos(ledger)
    if not args.force and (item["slug"] in tracked or item["video_path"].name in tracked):
        print(
            f"[skip] {item['slug']} is already tracked in {ledger_path.name}. Pass --force to schedule again.",
            file=sys.stderr,
        )
        return 1

    if args.slot:
        dt = yt.parse_schedule_datetime(args.slot)
        label = "Custom Slot"
    else:
        dt, label = find_next_slots(ledger, count=1, start_date_str=args.start_date)[0]

    return execute_schedule_batch(
        ledger=ledger,
        ledger_path=ledger_path,
        plan=[(item, dt, label)],
        profile_dir=Path(args.profile_dir).expanduser().resolve(),
        cdp_url=args.cdp,
        headless=args.headless,
        review=args.review,
        wait_for_checks=args.wait_for_checks,
        dry_run=args.dry_run,
    )


def cmd_batch(args: argparse.Namespace) -> int:
    ledger_path = Path(args.schedule_file).resolve()
    ledger = load_ledger(ledger_path)
    tracked = set() if args.force else already_tracked_videos(ledger)

    items: list[dict[str, Any]] = []
    if args.all_ready:
        items = discover_ready_items(ledger, include_tracked=args.force)
    elif args.targets:
        for t in args.targets:
            item = resolve_item(target=t, channel_url=ledger.get("channel_url"))
            if not args.force and (item["slug"] in tracked or item["video_path"].name in tracked):
                print(f"[skip] {item['slug']} already tracked in {ledger_path.name} (use --force to override).")
                continue
            items.append(item)
    else:
        print("Provide project slugs / upload.json paths, OR pass --all-ready.", file=sys.stderr)
        return 2

    if args.limit and len(items) > args.limit:
        items = items[: args.limit]

    if not items:
        print("No unscheduled ready videos found. Create projects/<slug>/upload.json or pass video slugs.")
        return 0

    slots = find_next_slots(ledger, count=len(items), start_date_str=args.start_date)
    plan = [(item, dt, label) for item, (dt, label) in zip(items, slots)]

    return execute_schedule_batch(
        ledger=ledger,
        ledger_path=ledger_path,
        plan=plan,
        profile_dir=Path(args.profile_dir).expanduser().resolve(),
        cdp_url=args.cdp,
        headless=args.headless,
        review=args.review,
        wait_for_checks=args.wait_for_checks,
        dry_run=args.dry_run,
    )


def add_browser_flags(sub: argparse.ArgumentParser) -> None:
    sub.add_argument("--profile-dir", default=str(yt.DEFAULT_PROFILE_DIR), help="Persistent Chrome profile directory.")
    sub.add_argument("--cdp", default=None, help="Attach to an already-open Chrome via CDP.")
    sub.add_argument("--headless", action="store_true", help="Run Chrome headless.")
    sub.add_argument("--review", action="store_true", help="Pause on Visibility screen before clicking Schedule.")
    sub.add_argument("--wait-for-checks", action="store_true", help="Wait for YouTube copyright checks before clicking Schedule.")
    sub.add_argument("--dry-run", action="store_true", help="Preview assigned slots without uploading.")
    sub.add_argument("--start-date", default=None, help="Earliest date to start assigning slots (YYYY-MM-DD).")
    sub.add_argument("--force", action="store_true", help="Allow scheduling a video even if already tracked in schedule.json.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="2-videos/day YouTube Shorts scheduler & batch weekend uploader.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--schedule-file",
        default=str(DEFAULT_SCHEDULE_FILE),
        help=f"Path to schedule ledger JSON (default: {DEFAULT_SCHEDULE_FILE}).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Show tracked schedule and next open slots.")
    p_status.add_argument("--upcoming", type=int, default=6, help="Number of upcoming open slots to display.")
    p_status.set_defaults(func=cmd_status)

    p_next = sub.add_parser("next", help="Show the next N open schedule slots.")
    p_next.add_argument("--count", type=int, default=6, help="Number of slots to print.")
    p_next.add_argument("--start-date", default=None, help="Start scanning from YYYY-MM-DD.")
    p_next.set_defaults(func=cmd_next)

    p_cfg = sub.add_parser("config", help="Update daily slot times, channel URL, or lead time.")
    p_cfg.add_argument("--slots", default=None, help="Comma-separated 24h daily slot times, e.g. '10:00,19:00'.")
    p_cfg.add_argument("--channel-url", default=None, help="YouTube Studio channel URL.")
    p_cfg.add_argument("--min-lead-minutes", type=int, default=None, help="Minimum minutes ahead of now to schedule.")
    p_cfg.set_defaults(func=cmd_config)

    p_rm = sub.add_parser("remove", help="Remove a tracked entry from schedule.json.")
    p_rm.add_argument("--slot", default=None, help="Slot key to remove (e.g. 2026-12-12T10:00).")
    p_rm.add_argument("--slug", default=None, help="Video slug to remove.")
    p_rm.set_defaults(func=cmd_remove)

    p_add = sub.add_parser("add", help="Schedule a single Short into the next open slot.")
    p_add.add_argument("--slug", default=None, help="Project slug (looks up projects/<slug>/upload.json).")
    p_add.add_argument("--meta", default=None, help="Path to upload.json metadata file.")
    p_add.add_argument("--video", default=None, help="Path to .mp4 video file.")
    p_add.add_argument("--title", default=None, help="Video title.")
    p_add.add_argument("--description", default=None, help="Video description.")
    p_add.add_argument("--tags", default=None, help="Comma-separated tags.")
    p_add.add_argument("--made-for-kids", action=argparse.BooleanOptionalAction, default=None)
    p_add.add_argument("--channel-url", default=None, help="Override target YouTube Studio channel URL.")
    p_add.add_argument("--slot", default=None, help="Explicit slot override: 'YYYY-MM-DD HH:MM'.")
    add_browser_flags(p_add)
    p_add.set_defaults(func=cmd_add)

    p_batch = sub.add_parser("batch", help="Batch-schedule multiple Shorts across upcoming 2/day slots.")
    p_batch.add_argument("targets", nargs="*", help="Project slugs or upload.json paths to schedule in order.")
    p_batch.add_argument("--all-ready", action="store_true", help="Auto-discover all unscheduled projects/*/upload.json files.")
    p_batch.add_argument("--limit", type=int, default=None, help="Max number of videos to schedule in this run (e.g. 14 for 1 week).")
    add_browser_flags(p_batch)
    p_batch.set_defaults(func=cmd_batch)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
