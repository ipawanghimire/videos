#!/usr/bin/env python3
"""
Upload a vertical video to YouTube Shorts via a logged-in Chrome browser (Playwright).

No YouTube Data API keys, OAuth app verification, or quota limits required.
You sign in once in real Google Chrome; this script reuses your logged-in session
(or attaches to an already-open Chrome window via CDP).

Quick Start:
  1. Sign in once (opens real Chrome to YouTube Studio; session saved locally):
     .venv/bin/python scripts/upload_youtube_short.py --login

  2. Upload a Short (defaults to --visibility unlisted for safety):
     .venv/bin/python scripts/upload_youtube_short.py \\
       --video exports/plants-come-to-life.mp4 \\
       --title "What If Every Plant Came to Life? #Shorts" \\
       --description "What would happen if every plant suddenly woke up?" \\
       --tags "shorts,whatif,3danimation" \\
       --visibility unlisted

  3. First-run review mode (fills everything, pauses before clicking Save/Publish):
     .venv/bin/python scripts/upload_youtube_short.py \\
       --video exports/plants-come-to-life.mp4 \\
       --title "What If Every Plant Came to Life?" \\
       --review

  4. Attach to an already-running Chrome started with --remote-debugging-port=9222:
     .venv/bin/python scripts/upload_youtube_short.py \\
       --cdp http://127.0.0.1:9222 \\
       --video exports/plants-come-to-life.mp4 \\
       --title "My Short"
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROFILE_DIR = WORKSPACE_ROOT / ".youtube-browser-profile"
DEFAULT_DEBUG_SCREENSHOT = WORKSPACE_ROOT / "exports" / ".upload_debug.png"
STUDIO_URL = "https://studio.youtube.com"

CHROME_MAC_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def probe_video(video_path: Path) -> dict[str, Any]:
    """Run ffprobe to verify dimensions, aspect ratio, and duration for YouTube Shorts."""
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return {"size_mb": round(video_path.stat().st_size / (1024 * 1024), 2)}

    cmd = [
        ffprobe,
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate",
        "-show_entries", "format=duration,size",
        "-of", "json",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        return {"size_mb": round(video_path.stat().st_size / (1024 * 1024), 2)}

    data = json.loads(res.stdout)
    stream = (data.get("streams") or [{}])[0]
    fmt = data.get("format") or {}
    width = int(stream.get("width") or 0)
    height = int(stream.get("height") or 0)
    duration = float(fmt.get("duration") or 0.0)
    size_mb = round(int(fmt.get("size") or video_path.stat().st_size) / (1024 * 1024), 2)
    return {
        "width": width,
        "height": height,
        "duration": round(duration, 2),
        "size_mb": size_mb,
        "is_vertical_or_square": height >= width if (width and height) else None,
        "is_short_duration": duration <= 180.0 if duration else None,
    }


def load_metadata(args: argparse.Namespace) -> dict[str, Any]:
    """Merge optional --meta JSON file with CLI flags (CLI flags take precedence)."""
    meta: dict[str, Any] = {}
    if args.meta:
        meta_path = Path(args.meta)
        if not meta_path.exists():
            raise FileNotFoundError(f"Metadata JSON not found: {meta_path}")
        meta = json.loads(meta_path.read_text(encoding="utf-8"))

    video = args.video or meta.get("video")
    thumbnail = args.thumbnail or meta.get("thumbnail")
    related_video = args.related_video if args.related_video is not None else meta.get("related_video")
    title = args.title if args.title is not None else meta.get("title")
    description = args.description if args.description is not None else meta.get("description", "")
    schedule_str = args.schedule if args.schedule is not None else meta.get("schedule")
    visibility = (args.visibility or meta.get("visibility") or ("schedule" if schedule_str else "unlisted")).lower()
    if schedule_str and visibility != "draft":
        visibility = "schedule"
    made_for_kids = args.made_for_kids if args.made_for_kids is not None else bool(meta.get("made_for_kids", False))

    raw_tags = args.tags if args.tags is not None else meta.get("tags", [])
    if isinstance(raw_tags, str):
        tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
    elif isinstance(raw_tags, list):
        tags = [str(t).strip() for t in raw_tags if str(t).strip()]
    else:
        tags = []

    if not title and video:
        stem = Path(video).stem.replace("-", " ").replace("_", " ").strip()
        title = stem.title()

    if args.add_shorts_tag and title and "#shorts" not in title.lower():
        if len(title) + 8 <= 100:
            title = f"{title} #Shorts"
        elif "#shorts" not in description.lower():
            description = f"{description}\n\n#Shorts".strip()

    if title and len(title) > 100:
        print(f"[warn] Title is {len(title)} chars; truncating to YouTube's 100-char limit.", file=sys.stderr)
        title = title[:100].rstrip()

    if len(description) > 5000:
        print(f"[warn] Description is {len(description)} chars; truncating to 5000 chars.", file=sys.stderr)
        description = description[:5000]

    return {
        "video": Path(video).expanduser().resolve() if video else None,
        "thumbnail": Path(thumbnail).expanduser().resolve() if thumbnail else None,
        "related_video": related_video or None,
        "title": title or "",
        "description": description or "",
        "tags": tags,
        "visibility": visibility,
        "schedule": schedule_str,
        "made_for_kids": made_for_kids,
        "channel_url": args.channel_url or meta.get("channel_url") or STUDIO_URL,
    }


def first_visible(page: Any, selectors: list[str], timeout_ms: int = 15000) -> Any:
    """Return the first locator matching any selector in `selectors` that becomes visible."""
    deadline = time.time() + (timeout_ms / 1000.0)
    last_err: Exception | None = None
    while time.time() < deadline:
        for sel in selectors:
            try:
                loc = page.locator(sel).first
                if loc.is_visible(timeout=250):
                    return loc
            except Exception as exc:
                last_err = exc
        time.sleep(0.25)
    raise TimeoutError(f"None of the expected elements became visible within {timeout_ms}ms: {selectors} ({last_err})")


def is_login_page(url: str) -> bool:
    return any(host in url for host in ("accounts.google.com", "myaccount.google.com", "signin"))


def wait_for_studio_logged_in(
    page: Any,
    interactive: bool,
    studio_url: str = STUDIO_URL,
    timeout_sec: int = 300,
) -> None:
    """Ensure the browser is logged into YouTube Studio."""
    page.goto(studio_url, wait_until="domcontentloaded", timeout=60000)
    time.sleep(2.5)

    if is_login_page(page.url):
        if not interactive:
            raise RuntimeError(
                "Not logged into YouTube Studio (redirected to Google Sign-In).\n"
                "Run once to sign in and save your session:\n"
                "  .venv/bin/python scripts/upload_youtube_short.py --login"
            )
        print(
            "\n[login] Google Sign-In opened in Chrome.\n"
            "        Complete your login (and choose your YouTube channel if prompted).\n"
            "        Waiting until YouTube Studio loads...",
            flush=True,
        )

    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        url = page.url
        if "studio.youtube.com" in url and not is_login_page(url):
            # Confirm Studio UI chrome has rendered
            for sel in ("#create-icon", "#upload-icon", "ytcp-entity-page", "ytcp-home-button", "ytcp-header"):
                try:
                    if page.locator(sel).first.is_visible(timeout=500):
                        return
                except Exception:
                    pass
        time.sleep(1.0)

    raise TimeoutError(
        f"Timed out after {timeout_sec}s waiting for YouTube Studio to load (current URL: {page.url})."
    )


def open_upload_dialog(page: Any) -> None:
    """Click Create -> Upload videos (or direct upload button) in YouTube Studio."""
    # Direct upload icon on dashboard header (if visible)
    for direct_sel in ("#upload-icon", "ytcp-icon-button#upload-icon"):
        try:
            loc = page.locator(direct_sel).first
            if loc.is_visible(timeout=1500):
                loc.click()
                return
        except Exception:
            pass

    # Otherwise click the top-right "Create" button, then "Upload videos"
    create_btn = first_visible(
        page,
        [
            "ytcp-button#create-icon",
            "#create-icon",
            'button[aria-label="Create"]',
            'ytcp-button:has-text("Create")',
        ],
        timeout_ms=20000,
    )
    create_btn.click()

    upload_item = first_visible(
        page,
        [
            "tp-yt-paper-item#text-item-0",
            'tp-yt-paper-item:has-text("Upload videos")',
            '[role="menuitem"]:has-text("Upload videos")',
            'yt-formatted-string:has-text("Upload videos")',
        ],
        timeout_ms=10000,
    )
    upload_item.click()


def clear_and_type_contenteditable(locator: Any, text: str) -> None:
    """Reliably replace text inside YouTube Studio's contenteditable div#textbox."""
    locator.click()
    time.sleep(0.15)
    # Use Meta+A on macOS and Control+A elsewhere
    mod = "Meta" if sys.platform == "darwin" else "Control"
    locator.press(f"{mod}+a")
    locator.press("Backspace")
    time.sleep(0.1)
    if text:
        # insert_text handles newlines & Unicode emojis cleanly without key-event hiccups
        locator.page.keyboard.insert_text(text)


def extract_video_url(page: Any) -> str | None:
    """Read the generated video/Short URL from the upload dialog sidebar."""
    for sel in (
        'a.style-scope.ytcp-video-info[href*="youtu"]',
        'a[href*="youtube.com/shorts/"]',
        'a[href*="youtu.be/"]',
    ):
        try:
            loc = page.locator(sel).first
            if loc.is_visible(timeout=1000):
                href = loc.get_attribute("href")
                if href:
                    return href.strip()
        except Exception:
            pass
    return None


def wait_for_upload_complete(page: Any, timeout_sec: int = 600) -> str:
    """Wait until the video finishes uploading (before clicking Save/Publish)."""
    print("[upload] Waiting for video upload to finish...", flush=True)
    deadline = time.time() + timeout_sec
    last_status = ""
    while time.time() < deadline:
        status_text = ""
        for sel in (
            "ytcp-video-upload-progress span.progress-label",
            "span.progress-label.ytcp-video-upload-progress",
            "ytcp-uploads-dialog span.progress-label",
        ):
            try:
                loc = page.locator(sel).first
                if loc.is_visible(timeout=500):
                    status_text = (loc.inner_text() or "").strip()
                    break
            except Exception:
                pass

        if status_text and status_text != last_status:
            print(f"         Status: {status_text}", flush=True)
            last_status = status_text

        lower = status_text.lower()
        # Done uploading once YouTube moves to processing, checks, or complete
        if any(
            kw in lower
            for kw in (
                "checks complete",
                "no issues found",
                "finished processing",
                "processing up to",
                "processing hd",
                "processing sd",
                "processing 4k",
                "checking",
                "upload complete",
                "100% uploaded",
                "uploading 100%",
            )
        ):
            return status_text

        # If status says "Uploading X%" where X < 100, keep waiting
        if re.search(r"uploading\s+\d+%", lower) and "100%" not in lower:
            time.sleep(2.0)
            continue

        # Also check if done-button is already enabled and status doesn't mention uploading
        try:
            done_btn = page.locator("#done-button").first
            if done_btn.is_visible(timeout=300):
                aria_disabled = done_btn.get_attribute("aria-disabled")
                if aria_disabled != "true" and "uploading" not in lower:
                    return status_text or "Ready"
        except Exception:
            pass

        time.sleep(2.0)

    raise TimeoutError(f"Upload did not finish within {timeout_sec}s (last status: {last_status!r})")


def parse_schedule_datetime(schedule_str: str) -> datetime:
    """Parse 'YYYY-MM-DD HH:MM' or ISO 'YYYY-MM-DDTHH:MM' into a naive local datetime."""
    cleaned = schedule_str.strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(cleaned, fmt)
        except ValueError:
            pass
    raise ValueError(f"Invalid --schedule format: {schedule_str!r}. Expected 'YYYY-MM-DD HH:MM' (e.g. '2026-12-12 19:00').")


def format_date_like_sample(target_dt: datetime, sample: str) -> str:
    """Format target_dt matching the exact locale format already shown in YouTube's date picker."""
    s = (sample or "").strip()
    # e.g. "12 Dec 2026" (en-GB / NP / AU)
    if re.match(r"^\d{1,2}\s+[A-Za-z]{3,}\s+\d{4}$", s):
        return f"{target_dt.day} {target_dt.strftime('%b %Y')}"
    # e.g. "Dec 12, 2026" (en-US)
    if re.match(r"^[A-Za-z]{3,}\s+\d{1,2},\s+\d{4}$", s):
        return f"{target_dt.strftime('%b')} {target_dt.day}, {target_dt.year}"
    # e.g. "2026-12-12"
    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        return target_dt.strftime("%Y-%m-%d")
    # Default fallback understood by YouTube Studio
    return f"{target_dt.strftime('%b')} {target_dt.day}, {target_dt.year}"


def format_time_like_sample(target_dt: datetime, sample: str) -> str:
    """Format target_dt time matching 12h AM/PM or 24h HH:MM shown in YouTube's time picker."""
    s = (sample or "").strip().lower()
    if "am" in s or "pm" in s:
        hour12 = target_dt.hour % 12 or 12
        ampm = "AM" if target_dt.hour < 12 else "PM"
        return f"{hour12}:{target_dt.minute:02d} {ampm}"
    return target_dt.strftime("%H:%M")


def configure_schedule(page: Any, schedule_dt: datetime) -> None:
    """Expand YouTube Studio's Schedule panel and set exact date & time."""
    # Expand the Schedule container (#second-container-expand-button or Schedule radio)
    expand = first_visible(
        page,
        [
            "#second-container-expand-button",
            'tp-yt-paper-radio-button[name="SCHEDULE"]',
            "#schedule-radio-button",
            '#second-container:has-text("Schedule")',
        ],
        timeout_ms=15000,
    )
    expand.scroll_into_view_if_needed()
    expand.click()
    time.sleep(0.7)

    mod = "Meta" if sys.platform == "darwin" else "Control"

    # 1. Set Date
    date_trigger = first_visible(
        page,
        [
            "ytcp-text-dropdown-trigger#datepicker-trigger",
            "#datepicker-trigger",
        ],
        timeout_ms=10000,
    )
    date_trigger.scroll_into_view_if_needed()
    trigger_text = (date_trigger.inner_text() or "").strip()
    date_trigger.click()
    time.sleep(0.5)

    date_input = first_visible(
        page,
        [
            "ytcp-date-picker input",
            "tp-yt-paper-dialog ytcp-date-picker input",
            'input[aria-label*="date" i]',
        ],
        timeout_ms=10000,
    )
    existing_date = (date_input.input_value() or trigger_text).strip()
    formatted_date = format_date_like_sample(schedule_dt, existing_date)
    print(f"[schedule] Setting date: {formatted_date} (detected locale sample: {existing_date!r})", flush=True)
    date_input.click()
    date_input.press(f"{mod}+a")
    date_input.fill(formatted_date)
    date_input.press("Enter")
    time.sleep(0.5)

    # 2. Set Time
    time_input = first_visible(
        page,
        [
            "#time-of-day-container input",
            "ytcp-form-input-container#time-of-day-container input",
            "ytcp-datetime-picker tp-yt-paper-input input",
            'input[aria-label*="time" i]',
        ],
        timeout_ms=10000,
    )
    time_input.scroll_into_view_if_needed()
    existing_time = (time_input.input_value() or "").strip()
    formatted_time = format_time_like_sample(schedule_dt, existing_time)
    print(f"[schedule] Setting time: {formatted_time} (detected locale sample: {existing_time!r})", flush=True)
    time_input.click()
    time.sleep(0.25)
    time_input.press(f"{mod}+a")
    time_input.fill(formatted_time)
    time_input.press("Enter")
    time.sleep(0.4)

    # If a dropdown menu is still open with matching time option, click it to ensure commitment
    try:
        opt = page.locator(f'tp-yt-paper-item:has-text("{formatted_time}")').first
        if opt.is_visible(timeout=500):
            opt.click()
            time.sleep(0.3)
    except Exception:
        pass


def attach_related_video(page: Any, query: str) -> bool:
    """Link a Short to a related long-form video on the same channel in YouTube Studio."""
    print(f"[related] Linking related video matching: {query!r}...", flush=True)
    try:
        # Locate the Related video row/button on the Details or Video elements screen
        trigger = first_visible(
            page,
            [
                'ytcp-related-video-picker',
                '#related-video-container',
                'ytcp-form-input-container:has-text("Related video")',
                'button:has-text("Related video")',
                'div.label:has-text("Related video")',
                '[aria-label*="Related video" i]',
            ],
            timeout_ms=6000,
        )
        trigger.scroll_into_view_if_needed()
        trigger.click()
        time.sleep(1.2)

        # Wait for the video picker dialog to open
        dialog = first_visible(
            page,
            [
                "ytcp-video-pick-dialog",
                "ytcp-entity-picker-dialog",
                'tp-yt-paper-dialog:has-text("Choose a video")',
                'tp-yt-paper-dialog:has-text("Select a video")',
                'tp-yt-paper-dialog:has-text("Your videos")',
            ],
            timeout_ms=10000,
        )

        # Optional search inside the dialog if a search input exists
        search_inp = dialog.locator('input#search-input, input[type="search"], input[placeholder*="Search" i]').first
        if search_inp.count() > 0 and search_inp.is_visible(timeout=1500):
            search_inp.click()
            search_inp.fill(query)
            search_inp.press("Enter")
            time.sleep(1.5)

        # Click the matching video row inside the picker dialog
        row = dialog.locator(
            f'ytcp-entity-card:has-text("{query}"), '
            f'div:has-text("{query}")'
        ).first
        if row.count() > 0 and row.is_visible(timeout=4000):
            row.click()
            time.sleep(0.8)
            print(f"[related] Selected related video: {query}", flush=True)
            return True

        # Fallback: click the first video card if query was an ID and search filtered to 1 item
        first_card = dialog.locator("ytcp-entity-card, .video-card, ytcp-video-pick-dialog-row").first
        if first_card.count() > 0 and first_card.is_visible(timeout=2000):
            first_card.click()
            time.sleep(0.8)
            print("[related] Selected top video card in picker!", flush=True)
            return True

        print("[warn] Could not find matching video card in Related Video dialog.", file=sys.stderr)
        return False
    except Exception as exc:
        print(f"[warn] Related video picker not available on this screen ({exc}).", file=sys.stderr)
        return False


def fill_and_upload(
    page: Any,
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    visibility: str,
    schedule: str | None,
    made_for_kids: bool,
    review: bool,
    wait_for_checks: bool,
    thumbnail_path: Path | None = None,
    related_video: str | None = None,
) -> str | None:
    """Drive the YouTube Studio upload modal from file selection to Save/Publish."""
    print(f"[upload] Opening upload dialog for {video_path.name}...", flush=True)
    open_upload_dialog(page)

    # Set video file on the hidden file input
    file_input = page.locator('input[type="file"][name="Filedata"]').first
    try:
        file_input.wait_for(state="attached", timeout=15000)
    except Exception:
        file_input = page.locator('input[type="file"]').first
        file_input.wait_for(state="attached", timeout=10000)

    file_input.set_input_files(str(video_path))
    print("[upload] File attached. Waiting for Details form...", flush=True)

    # 1. Details — Title
    title_box = first_visible(
        page,
        [
            "ytcp-social-suggestions-textbox#title-textarea div#textbox",
            "#title-textarea #textbox",
            'div#textbox[aria-label*="Add a title"]',
        ],
        timeout_ms=30000,
    )
    time.sleep(0.5)
    if title:
        print(f"[details] Setting title: {title}", flush=True)
        clear_and_type_contenteditable(title_box, title)

    # 1. Details — Description
    if description:
        print("[details] Setting description...", flush=True)
        desc_box = first_visible(
            page,
            [
                "ytcp-social-suggestions-textbox#description-textarea div#textbox",
                "#description-textarea #textbox",
                'div#textbox[aria-label*="Tell viewers about your video"]',
            ],
            timeout_ms=15000,
        )
        clear_and_type_contenteditable(desc_box, description)

    # 1. Details — Custom Thumbnail (optional, ideal for 16:9 long-form videos)
    if thumbnail_path:
        if not thumbnail_path.exists():
            print(f"[warn] Thumbnail file not found: {thumbnail_path}", file=sys.stderr)
        else:
            upload_thumb = thumbnail_path
            # YouTube enforces a strict 2 MB limit on custom thumbnails; auto-compress to crisp JPEG if needed
            if upload_thumb.stat().st_size > 1_900_000 and shutil.which("ffmpeg"):
                jpg_thumb = upload_thumb.with_suffix(".yt.jpg")
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-loglevel", "error",
                        "-i", str(upload_thumb),
                        "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2",
                        "-q:v", "2",
                        str(jpg_thumb),
                    ],
                    check=False,
                )
                if jpg_thumb.exists() and jpg_thumb.stat().st_size > 0:
                    upload_thumb = jpg_thumb
            print(f"[details] Uploading custom thumbnail: {upload_thumb.name} ({upload_thumb.stat().st_size // 1024} KB)...", flush=True)
            try:
                thumb_input = page.locator(
                    'ytcp-video-thumbnail-with-info input#file-loader, '
                    'ytcp-thumbnails-compact-editor input#file-loader, '
                    'input#file-loader[accept*="image"], '
                    'input[type="file"][accept*="image"]'
                ).first
                thumb_input.wait_for(state="attached", timeout=15000)
                thumb_input.set_input_files(str(upload_thumb))
                time.sleep(1.5)
                print("[details] Custom thumbnail attached!", flush=True)
            except Exception as exc:
                print(f"[warn] Could not attach custom thumbnail automatically ({exc}); continuing upload.", file=sys.stderr)

    # 1. Details — Audience ("Made for kids" — required)
    audience_sel = (
        'tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_MFK"]'
        if made_for_kids
        else 'tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]'
    )
    audience_fallback = (
        'tp-yt-paper-radio-button:has-text("Yes, it\'s made for kids")'
        if made_for_kids
        else 'tp-yt-paper-radio-button:has-text("No, it\'s not made for kids")'
    )
    audience_radio = first_visible(page, [audience_sel, audience_fallback], timeout_ms=15000)
    audience_radio.scroll_into_view_if_needed()
    audience_radio.click()
    print(f"[details] Made for kids = {made_for_kids}", flush=True)

    # 1. Details — Tags (optional, inside "Show more")
    if tags:
        print(f"[details] Adding {len(tags)} tags...", flush=True)
        try:
            show_more = first_visible(
                page,
                [
                    "ytcp-button#toggle-button",
                    '#toggle-button:has-text("Show more")',
                    'button:has-text("Show more")',
                ],
                timeout_ms=8000,
            )
            show_more.scroll_into_view_if_needed()
            show_more.click()
            time.sleep(0.4)

            tags_input = first_visible(
                page,
                [
                    'ytcp-form-input-container#tags-container input#text-input',
                    'input[aria-label="Tags"]',
                    'ytcp-free-text-chip-bar input#text-input',
                ],
                timeout_ms=10000,
            )
            tags_input.scroll_into_view_if_needed()
            tags_input.click()
            tags_input.fill(", ".join(tags))
            tags_input.press("Enter")
            time.sleep(0.3)
        except Exception as exc:
            print(f"[warn] Could not fill tags automatically ({exc}); continuing upload.", file=sys.stderr)

    video_url = extract_video_url(page)
    if video_url:
        print(f"[info] Video URL: {video_url}", flush=True)

    # 2 -> 3 -> 4. Advance through Video elements -> Checks -> Visibility
    related_done = False
    if related_video:
        related_done = attach_related_video(page, related_video)

    for step_name in ("Video elements", "Checks", "Visibility"):
        next_btn = first_visible(
            page,
            [
                "ytcp-button#next-button",
                "#next-button",
                'button[aria-label="Next"]',
            ],
            timeout_ms=15000,
        )
        next_btn.click()
        print(f"[step] Moved to {step_name}", flush=True)
        time.sleep(0.8)
        if step_name == "Video elements" and related_video and not related_done:
            related_done = attach_related_video(page, related_video)

    # Re-check URL once on Visibility tab
    if not video_url:
        video_url = extract_video_url(page)

    # 4. Visibility / Schedule selection
    if visibility == "schedule" or schedule:
        if not schedule:
            raise ValueError("Visibility 'schedule' requires --schedule 'YYYY-MM-DD HH:MM'.")
        schedule_dt = parse_schedule_datetime(schedule)
        if schedule_dt <= datetime.now():
            raise ValueError(f"Scheduled time {schedule_dt.strftime('%Y-%m-%d %H:%M')} is in the past.")
        configure_schedule(page, schedule_dt)
        print(f"[visibility] Scheduled for: {schedule_dt.strftime('%Y-%m-%d %H:%M')}", flush=True)
    elif visibility != "draft":
        vis_map = {
            "private": ('tp-yt-paper-radio-button[name="PRIVATE"]', 'tp-yt-paper-radio-button:has-text("Private")'),
            "unlisted": ('tp-yt-paper-radio-button[name="UNLISTED"]', 'tp-yt-paper-radio-button:has-text("Unlisted")'),
            "public": ('tp-yt-paper-radio-button[name="PUBLIC"]', 'tp-yt-paper-radio-button:has-text("Public")'),
        }
        if visibility not in vis_map:
            raise ValueError(f"Unsupported visibility: {visibility!r}. Use private, unlisted, public, schedule, or draft.")

        vis_radio = first_visible(page, list(vis_map[visibility]), timeout_ms=15000)
        vis_radio.scroll_into_view_if_needed()
        vis_radio.click()
        print(f"[visibility] Selected: {visibility}", flush=True)

    # Wait for upload transfer (and optionally copyright checks) to finish
    status = wait_for_upload_complete(page)
    if wait_for_checks and "checks complete" not in status.lower() and "no issues" not in status.lower():
        print("[upload] Waiting for YouTube copyright checks to complete...", flush=True)
        deadline = time.time() + 300
        while time.time() < deadline:
            try:
                lbl = page.locator("ytcp-video-upload-progress span.progress-label").first.inner_text(timeout=1000)
                if any(k in lbl.lower() for k in ("checks complete", "no issues")):
                    print(f"         Status: {lbl}", flush=True)
                    break
            except Exception:
                pass
            time.sleep(3.0)

    if not video_url:
        video_url = extract_video_url(page)

    if visibility == "draft":
        print("[done] Saved fields as draft (not clicking Save/Publish).", flush=True)
        if review:
            input("\n[review] Inspect the draft in Chrome, then press Enter to close...")
        return video_url

    if review:
        print(
            "\n[review] All fields are filled and visibility is set.\n"
            f"         Video URL: {video_url or '(check Chrome window)'}\n"
            "         Review everything in Chrome and click Save/Publish manually,\n"
            "         OR press Enter here to let the script click Save/Publish (Ctrl+C to abort).",
            flush=True,
        )
        try:
            input()
        except KeyboardInterrupt:
            print("\n[aborted] Left Chrome dialog untouched.", flush=True)
            return video_url

    # Click Save / Publish (#done-button)
    done_btn = first_visible(
        page,
        [
            "ytcp-button#done-button",
            "#done-button",
        ],
        timeout_ms=15000,
    )
    if done_btn.is_visible():
        done_btn.click()
        print(f"[publish] Clicked Save/Publish ({visibility}). Waiting for confirmation...", flush=True)

        # Wait for confirmation dialog ("Video published" / "Video saved" / "Video scheduled")
        try:
            first_visible(
                page,
                [
                    "ytcp-video-share-dialog",
                    'ytcp-dialog:has-text("Video scheduled")',
                    'ytcp-dialog:has-text("Video published")',
                    'ytcp-dialog:has-text("Video saved")',
                    'ytcp-button#close-button',
                ],
                timeout_ms=30000,
            )
            if not video_url:
                video_url = extract_video_url(page)
        except TimeoutError:
            print("[warn] Did not see confirmation popup within 30s; verify in YouTube Studio.", file=sys.stderr)

    return video_url


def open_browser(
    pw: Any,
    profile_dir: Path,
    cdp_url: str | None,
    headless: bool,
) -> tuple[Any, Any, bool]:
    """
    Return (context_or_browser_to_close, page, is_cdp).

    Uses real installed Google Chrome so Google Sign-In works cleanly.
    """
    if cdp_url:
        print(f"[browser] Connecting to existing Chrome at {cdp_url}...", flush=True)
        browser = pw.chromium.connect_over_cdp(cdp_url)
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.new_page()
        return browser, page, True

    profile_dir.mkdir(parents=True, exist_ok=True)
    print(f"[browser] Launching Chrome with persistent profile: {profile_dir}", flush=True)
    launch_kwargs: dict[str, Any] = {
        "user_data_dir": str(profile_dir),
        "headless": headless,
        "viewport": {"width": 1280, "height": 900},
        "ignore_default_args": ["--enable-automation"],
        "args": [
            "--disable-blink-features=AutomationControlled",
            "--no-first-run",
            "--no-default-browser-check",
        ],
    }
    if Path(CHROME_MAC_PATH).exists() or sys.platform != "darwin":
        launch_kwargs["channel"] = "chrome"

    context = pw.chromium.launch_persistent_context(**launch_kwargs)
    page = context.pages[0] if context.pages else context.new_page()
    return context, page, False


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Upload a vertical Short to YouTube Studio using a logged-in Chrome browser (no API).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--login", action="store_true", help="Open Chrome to YouTube Studio so you can sign in once and save the session.")
    parser.add_argument("--print-chrome-cmd", action="store_true", help="Print the macOS command to launch Chrome with remote debugging for --cdp.")
    parser.add_argument("--cdp", default=None, help="Attach to an already-open Chrome via CDP (e.g. http://127.0.0.1:9222).")
    parser.add_argument("--profile-dir", default=str(DEFAULT_PROFILE_DIR), help=f"Persistent Chrome profile directory (default: {DEFAULT_PROFILE_DIR}).")
    parser.add_argument("--channel-url", default=None, help="Target YouTube Studio channel URL (e.g. https://studio.youtube.com/channel/UC...).")
    parser.add_argument("--meta", default=None, help="Optional JSON file with {video, title, description, tags, visibility, made_for_kids, channel_url}.")
    parser.add_argument("--video", default=None, help="Path to the .mp4 video file to upload.")
    parser.add_argument("--thumbnail", default=None, help="Optional path to custom thumbnail image (.png/.jpg, <2MB).")
    parser.add_argument("--related-video", default=None, help="Optional title/query of channel video to attach as Related Video on a Short.")
    parser.add_argument("--title", default=None, help="Short title (max 100 chars). Defaults to filename if omitted.")
    parser.add_argument("--description", default=None, help="Video description (max 5000 chars).")
    parser.add_argument("--tags", default=None, help="Comma-separated tags (optional).")
    parser.add_argument(
        "--visibility",
        choices=["private", "unlisted", "public", "schedule", "draft"],
        default=None,
        help="Visibility setting (default: unlisted, or schedule if --schedule is provided).",
    )
    parser.add_argument(
        "--schedule",
        default=None,
        help="Schedule publish date/time in local time: 'YYYY-MM-DD HH:MM' (e.g. '2026-12-12 19:00').",
    )
    parser.add_argument(
        "--made-for-kids",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="Set audience to Made for Kids (default: --no-made-for-kids).",
    )
    parser.add_argument("--add-shorts-tag", action="store_true", help="Append #Shorts to title (or description) if not already present.")
    parser.add_argument("--review", action="store_true", help="Pause on the Visibility screen so you can inspect everything before clicking Save/Publish.")
    parser.add_argument("--wait-for-checks", action="store_true", help="Wait for YouTube copyright checks to finish before publishing.")
    parser.add_argument("--headless", action="store_true", help="Run Chrome headless (only works after you have already signed in with --login).")
    parser.add_argument("--keep-open", action="store_true", help="Leave the browser open after upload completes until you press Enter.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.print_chrome_cmd:
        profile = Path(args.profile_dir).expanduser().resolve()
        print(
            f'"{CHROME_MAC_PATH}" \\\n'
            f'  --remote-debugging-port=9222 \\\n'
            f'  --user-data-dir="{profile}" \\\n'
            f'  "https://studio.youtube.com"'
        )
        return 0

    from playwright.sync_api import sync_playwright

    profile_dir = Path(args.profile_dir).expanduser().resolve()

    if args.login:
        with sync_playwright() as pw:
            handle, page, is_cdp = open_browser(pw, profile_dir, args.cdp, headless=False)
            try:
                wait_for_studio_logged_in(page, interactive=True, studio_url=args.channel_url or STUDIO_URL, timeout_sec=600)
                print(
                    "\n[ok] YouTube Studio is logged in!\n"
                    f"     Session saved in: {profile_dir}\n"
                    "     (Switch to the exact channel you want in Chrome now if you manage multiple channels.)\n"
                    "     Press Enter to save and close Chrome...",
                    flush=True,
                )
                input()
            finally:
                if not is_cdp:
                    handle.close()
        return 0

    meta = load_metadata(args)
    video_path: Path | None = meta["video"]
    if not video_path:
        parser.error("Provide --video <path.mp4> (or --meta <file.json>, or --login to sign in first).")

    # Pre-flight ffprobe check
    info = probe_video(video_path)
    print(f"[preflight] {video_path.name} -> {json.dumps(info)}", flush=True)
    if info.get("is_vertical_or_square") is False:
        print(
            f"[warn] Video is landscape ({info.get('width')}x{info.get('height')}). "
            "YouTube requires vertical (9:16) or square (1:1) videos to be classified as a Short.",
            file=sys.stderr,
        )
    if info.get("is_short_duration") is False:
        print(
            f"[warn] Video is {info.get('duration')}s (> 180s). YouTube will treat it as a regular video, not a Short.",
            file=sys.stderr,
        )

    with sync_playwright() as pw:
        handle, page, is_cdp = open_browser(pw, profile_dir, args.cdp, headless=args.headless)
        try:
            wait_for_studio_logged_in(page, interactive=not args.headless, studio_url=meta["channel_url"])
            video_url = fill_and_upload(
                page=page,
                video_path=video_path,
                thumbnail_path=meta["thumbnail"],
                related_video=meta["related_video"],
                title=meta["title"],
                description=meta["description"],
                tags=meta["tags"],
                visibility=meta["visibility"],
                schedule=meta["schedule"],
                made_for_kids=meta["made_for_kids"],
                review=args.review,
                wait_for_checks=args.wait_for_checks,
            )
            print("\n=== Upload Complete ===", flush=True)
            print(f"Title:      {meta['title']}", flush=True)
            print(f"Visibility: {meta['visibility']}", flush=True)
            if meta["schedule"]:
                print(f"Scheduled:  {meta['schedule']}", flush=True)
            if video_url:
                print(f"URL:        {video_url}", flush=True)

            if args.keep_open:
                input("\nPress Enter to close browser...")
            return 0
        except Exception as exc:
            print(f"\n[error] Upload failed: {exc}", file=sys.stderr)
            try:
                DEFAULT_DEBUG_SCREENSHOT.parent.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(DEFAULT_DEBUG_SCREENSHOT), full_page=False)
                print(f"[debug] Saved screenshot to {DEFAULT_DEBUG_SCREENSHOT}", file=sys.stderr)
            except Exception:
                pass
            return 1
        finally:
            if is_cdp:
                # Don't close the user's running Chrome; just disconnect cleanly
                if not args.keep_open and not args.review and meta["visibility"] != "draft":
                    try:
                        page.close()
                    except Exception:
                        pass
            else:
                handle.close()


if __name__ == "__main__":
    raise SystemExit(main())
