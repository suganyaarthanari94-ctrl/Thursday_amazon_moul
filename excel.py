from pathlib import Path
import shutil
from urllib.parse import urlparse, unquote
from urllib.request import Request, urlopen
from urllib.parse import parse_qs
from email.message import Message
from playwright.sync_api import sync_playwright

TARGET_URL = "https://github.com/SheetJS/test_files/raw/master/xlsx/Book1.xlsx"
DEST_DIR = Path(r"C:\Users\Rahul\EXCEL")
FINAL_VIDEO_PATH = DEST_DIR / "excelvideo.webm"
FALLBACK_EXCEL_NAME = "downloaded_excel.xlsx"


def ensure_destination_folder() -> None:
    try:
        DEST_DIR.mkdir(parents=True, exist_ok=True)
    except Exception as exc:
        raise RuntimeError(f"Failed to create destination folder: {DEST_DIR}. Error: {exc}") from exc


def validate_target_url() -> None:
    parsed = urlparse(TARGET_URL)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise RuntimeError(
            "The target URL is invalid. Update TARGET_URL with a valid public Excel download page."
        )


def download_excel_file(url: str, destination_dir: Path) -> Path:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urlopen(request, timeout=60) as response:
            content_disposition = response.headers.get("Content-Disposition", "")
            filename = ""
            if content_disposition:
                msg = Message()
                msg["content-disposition"] = content_disposition
                filename = msg.get_param("filename", header="content-disposition")
            if not filename:
                filename = Path(unquote(urlparse(url).path)).name
            if not filename.lower().endswith((".xlsx", ".xls")):
                filename = FALLBACK_EXCEL_NAME

            final_path = destination_dir / filename
            with open(final_path, "wb") as file_handle:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    file_handle.write(chunk)

            print(f"Downloaded Excel file saved to: {final_path}")
            return final_path
    except Exception as exc:
        raise RuntimeError(f"Failed to download the Excel file from the public source. Error: {exc}") from exc


def move_video_to_required_path() -> None:
    video_files = sorted(DEST_DIR.glob("*.webm"))
    if not video_files:
        raise RuntimeError("No Playwright video file was produced. The browser session may not have finished recording.")

    latest_video = video_files[-1]
    if latest_video != FINAL_VIDEO_PATH:
        shutil.move(str(latest_video), str(FINAL_VIDEO_PATH))
    print(f"Final browser video saved at: {FINAL_VIDEO_PATH}")


def main() -> None:
    ensure_destination_folder()
    validate_target_url()

    print(f"Destination folder: {DEST_DIR}")
    print(f"Target page: {TARGET_URL}")

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=False)
            context = browser.new_context(
                accept_downloads=True,
                record_video_dir=str(DEST_DIR),
                record_video_size={"width": 1280, "height": 720},
            )
            page = context.new_page()

            print("Opening the GitHub-hosted workbook source in a visible Chromium browser window...")
            page.goto(TARGET_URL, wait_until="domcontentloaded", timeout=120000)
            page.wait_for_timeout(5000)

            try:
                file_path = download_excel_file(TARGET_URL, DEST_DIR)
                print(f"File download completed: {file_path}")
            except Exception as exc:
                raise RuntimeError(
                    "The Excel download process failed. Please confirm that the GitHub-hosted source URL is reachable and returns a valid .xlsx file. "
                    f"Error: {exc}"
                ) from exc
            finally:
                context.close()
                browser.close()

        move_video_to_required_path()
        print("\nAutomation completed successfully.")

    except Exception as exc:
        print(f"\nERROR: {exc}")
        raise


if __name__ == "__main__":
    main()
