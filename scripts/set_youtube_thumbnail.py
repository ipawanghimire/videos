#!/usr/bin/env python3
"""Set and save a custom thumbnail on an already-uploaded YouTube video via YouTube Studio."""
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

WORKSPACE = Path(__file__).resolve().parent.parent
PROFILE_DIR = WORKSPACE / ".youtube-browser-profile"
CHROME_MAC_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

VIDEO_ID = sys.argv[1]
THUMB_PATH = Path(sys.argv[2]).expanduser().resolve()


def main() -> int:
    assert THUMB_PATH.exists(), f"Thumbnail not found: {THUMB_PATH}"
    edit_url = f"https://studio.youtube.com/video/{VIDEO_ID}/edit"

    with sync_playwright() as pw:
        launch_kwargs = {
            "user_data_dir": str(PROFILE_DIR),
            "headless": False,
            "viewport": {"width": 1366, "height": 940},
            "ignore_default_args": ["--enable-automation"],
            "args": [
                "--disable-blink-features=AutomationControlled",
                "--no-first-run",
                "--no-default-browser-check",
            ],
        }
        if Path(CHROME_MAC_PATH).exists():
            launch_kwargs["channel"] = "chrome"

        ctx = pw.chromium.launch_persistent_context(**launch_kwargs)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            print(f"[nav] Opening {edit_url}...", flush=True)
            page.goto(edit_url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector("ytcp-video-metadata-editor, #title-textarea", timeout=30000)
            time.sleep(2.5)

            # Scroll to the Thumbnail section
            thumb_section = page.locator("ytcp-video-thumbnail-with-info, ytcp-thumbnails-compact-editor, #still-picker").first
            if thumb_section.count() > 0:
                thumb_section.scroll_into_view_if_needed()
                time.sleep(0.8)

            before_png = WORKSPACE / "exports" / ".thumb_before.png"
            page.screenshot(path=str(before_png))
            print(f"[debug] Saved {before_png}", flush=True)

            # Inspect all file inputs & visible thumbnail buttons
            inputs = page.locator('input[type="file"]')
            print(f"[info] Found {inputs.count()} file input(s) on page", flush=True)
            for i in range(inputs.count()):
                el = inputs.nth(i)
                print(
                    f"  input[{i}] id={el.get_attribute('id')} accept={el.get_attribute('accept')} name={el.get_attribute('name')}",
                    flush=True,
                )

            # Attach thumbnail directly via the image file input (clean & avoids native OS file dialog)
            img_input = page.locator('input[type="file"][accept*="image"]').first
            img_input.wait_for(state="attached", timeout=15000)
            print(f"[action] Setting thumbnail file on #file-loader: {THUMB_PATH.name}...", flush=True)
            img_input.set_input_files(str(THUMB_PATH))
            time.sleep(3.5)

            # Check if a Verification popup appeared!
            verify_dialog = page.locator('ytcp-dialog:has-text("Verify"), tp-yt-paper-dialog:has-text("Verify")').first
            if verify_dialog.count() > 0 and verify_dialog.is_visible(timeout=1000):
                print("[BLOCKED] YouTube still shows Verification popup!", flush=True)
                after_png = WORKSPACE / "exports" / ".thumb_after.png"
                page.screenshot(path=str(after_png))
                return 2

            # Wait up to 8s for Save button to become enabled, then click Save!
            save_btn = page.locator("ytcp-button#save").first
            save_btn.wait_for(state="visible", timeout=10000)
            clicked = False
            for _ in range(16):
                disabled = save_btn.get_attribute("disabled") or save_btn.get_attribute("aria-disabled")
                if disabled not in ("", "true"):
                    save_btn.click()
                    print("[save] Clicked Save! Waiting for changes to persist...", flush=True)
                    clicked = True
                    time.sleep(5.0)
                    break
                time.sleep(0.5)
            if not clicked:
                print("[warn] Save button stayed disabled after setting thumbnail.", flush=True)

            after_png = WORKSPACE / "exports" / ".thumb_after.png"
            page.screenshot(path=str(after_png))
            print(f"[debug] Saved {after_png}", flush=True)
            return 0
        finally:
            ctx.close()


if __name__ == "__main__":
    raise SystemExit(main())
