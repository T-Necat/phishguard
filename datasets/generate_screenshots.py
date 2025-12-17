"""
Screenshot Generator for Existing PhishGuard Text Data

This script converts existing text-based email samples to screenshot images
using the data already present in datasets/phishguard_test_100/text/
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime
import pandas as pd
from typing import Dict

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from playwright.async_api import async_playwright
    from tqdm import tqdm
except ImportError:
    print("Missing dependencies. Please install:")
    print("pip install playwright tqdm")
    print("playwright install chromium")
    sys.exit(1)


class EmailScreenshotGenerator:
    """Generates realistic email screenshots from text data"""

    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None

    async def initialize(self):
        """Initialize Playwright browser"""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(headless=True)
        self.context = await self.browser.new_context(
            viewport={'width': 1200, 'height': 900},
            device_scale_factor=2
        )
        self.page = await self.context.new_page()

    async def cleanup(self):
        """Clean up browser resources"""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()

    def parse_email_content(self, content: str) -> Dict[str, str]:
        """
        Parse email content to extract headers and body

        Args:
            content: Raw email content string

        Returns:
            Dictionary with parsed email fields
        """
        lines = content.split('\n')
        email_data = {
            'sender': '',
            'recipient': '',
            'subject': '',
            'date': '',
            'body': ''
        }

        body_lines = []
        in_body = False

        for line in lines:
            line_stripped = line.strip()

            if not in_body:
                if line_stripped.startswith('From:'):
                    email_data['sender'] = line_stripped[5:].strip()
                elif line_stripped.startswith('To:'):
                    email_data['recipient'] = line_stripped[3:].strip()
                elif line_stripped.startswith('Subject:'):
                    email_data['subject'] = line_stripped[8:].strip()
                elif line_stripped.startswith('Date:'):
                    email_data['date'] = line_stripped[5:].strip()
                elif not line_stripped or (line_stripped and not any(x in line_stripped[:20] for x in [':', 'From', 'To', 'Subject', 'Date'])):
                    in_body = True
                    if line_stripped:
                        body_lines.append(line)
            else:
                body_lines.append(line)

        email_data['body'] = '\n'.join(body_lines).strip()

        # Set defaults
        if not email_data['sender']:
            email_data['sender'] = 'noreply@example.com'
        if not email_data['recipient']:
            email_data['recipient'] = 'you@example.com'
        if not email_data['subject']:
            email_data['subject'] = 'No Subject'
        if not email_data['date']:
            email_data['date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0000')

        return email_data

    def create_email_html(self, email_data: Dict) -> str:
        """
        Create realistic HTML email template

        Args:
            email_data: Dictionary containing parsed email fields

        Returns:
            HTML string representing the email
        """
        sender = email_data['sender']
        recipient = email_data['recipient']
        subject = email_data['subject']
        date = email_data['date']
        body = email_data['body'].replace('\n', '<br>').replace('  ', '&nbsp;&nbsp;')

        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 30px;
                    min-height: 100vh;
                }}
                .email-container {{
                    max-width: 900px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 12px;
                    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                    overflow: hidden;
                }}
                .email-header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 25px 35px;
                    border-bottom: 3px solid rgba(255, 255, 255, 0.2);
                }}
                .email-subject {{
                    font-size: 26px;
                    font-weight: 700;
                    margin-bottom: 8px;
                    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
                }}
                .email-toolbar {{
                    background: #f8f9fa;
                    padding: 12px 35px;
                    border-bottom: 1px solid #e0e0e0;
                    display: flex;
                    gap: 15px;
                }}
                .toolbar-btn {{
                    padding: 8px 16px;
                    background: white;
                    border: 1px solid #ddd;
                    border-radius: 6px;
                    font-size: 13px;
                    color: #555;
                    cursor: pointer;
                }}
                .email-meta {{
                    background: #ffffff;
                    padding: 25px 35px;
                    border-bottom: 2px solid #f0f0f0;
                }}
                .meta-row {{
                    display: flex;
                    margin-bottom: 10px;
                    font-size: 14px;
                    align-items: baseline;
                }}
                .meta-label {{
                    font-weight: 700;
                    color: #444;
                    width: 90px;
                    flex-shrink: 0;
                }}
                .meta-value {{
                    color: #333;
                    flex: 1;
                    word-break: break-word;
                }}
                .email-body {{
                    padding: 35px;
                    font-size: 15px;
                    line-height: 1.7;
                    color: #333;
                    min-height: 400px;
                    background: white;
                }}
                .email-footer {{
                    background: #f9f9f9;
                    padding: 20px 35px;
                    border-top: 1px solid #e0e0e0;
                    font-size: 12px;
                    color: #888;
                    text-align: center;
                }}
                .watermark {{
                    margin-top: 10px;
                    padding-top: 10px;
                    border-top: 1px solid #ddd;
                    font-style: italic;
                    color: #999;
                }}
            </style>
        </head>
        <body>
            <div class="email-container">
                <div class="email-header">
                    <div class="email-subject">{subject}</div>
                </div>
                <div class="email-toolbar">
                    <div class="toolbar-btn">↩ Reply</div>
                    <div class="toolbar-btn">↪ Forward</div>
                    <div class="toolbar-btn">🗑 Delete</div>
                    <div class="toolbar-btn">📁 Archive</div>
                </div>
                <div class="email-meta">
                    <div class="meta-row">
                        <span class="meta-label">From:</span>
                        <span class="meta-value">{sender}</span>
                    </div>
                    <div class="meta-row">
                        <span class="meta-label">To:</span>
                        <span class="meta-value">{recipient}</span>
                    </div>
                    <div class="meta-row">
                        <span class="meta-label">Date:</span>
                        <span class="meta-value">{date}</span>
                    </div>
                </div>
                <div class="email-body">
                    {body}
                </div>
                <div class="email-footer">
                    <div>PhishGuard Test Dataset - Simulated Email for Research Purposes</div>
                    <div class="watermark">⚠️ This is a simulated email for phishing detection testing</div>
                </div>
            </div>
        </body>
        </html>
        """

        return html_template

    async def generate_screenshot(self, email_content: str, output_path: Path) -> bool:
        """
        Generate screenshot from email content

        Args:
            email_content: Raw email content string
            output_path: Path where screenshot will be saved

        Returns:
            True if successful, False otherwise
        """
        try:
            # Parse email content
            email_data = self.parse_email_content(email_content)

            # Create HTML
            html_content = self.create_email_html(email_data)

            # Render and screenshot
            await self.page.set_content(html_content, wait_until='networkidle')
            await self.page.screenshot(path=str(output_path), full_page=True)

            return True

        except Exception as e:
            print(f"\nError generating screenshot: {e}")
            return False


async def main():
    """Main function to generate screenshots from existing text data"""

    # Paths
    dataset_dir = Path(__file__).parent / "phishguard_test_100"
    text_dir = dataset_dir / "text"
    images_dir = dataset_dir / "images"

    phishing_text_dir = text_dir / "phishing"
    legitimate_text_dir = text_dir / "legitimate"
    phishing_images_dir = images_dir / "phishing"
    legitimate_images_dir = images_dir / "legitimate"

    # Create image directories
    phishing_images_dir.mkdir(parents=True, exist_ok=True)
    legitimate_images_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("PhishGuard Screenshot Generator")
    print("=" * 70)
    print(f"\nSource: {text_dir}")
    print(f"Output: {images_dir}\n")

    # Initialize screenshot generator
    print("Initializing browser...")
    generator = EmailScreenshotGenerator()
    await generator.initialize()

    ground_truth_records = []

    # Process phishing emails
    phishing_files = sorted(phishing_text_dir.glob("*.json"))
    print(f"\nFound {len(phishing_files)} phishing text samples")

    print("\nGenerating phishing screenshots...")
    for json_file in tqdm(phishing_files, desc="Phishing"):
        try:
            # Read JSON
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Generate screenshot
            sample_id = data['sample_id'].replace('text_', 'img_')
            output_path = phishing_images_dir / f"{sample_id}.png"

            success = await generator.generate_screenshot(data['content'], output_path)

            if success:
                ground_truth_records.append({
                    'sample_id': sample_id,
                    'format': 'image',
                    'label': data['label'],
                    'attack_type': data.get('attack_type', ''),
                    'targeted_brand': data.get('targeted_brand', ''),
                    'source': 'text_conversion',
                    'generated_date': datetime.now().strftime('%Y-%m-%d')
                })

        except Exception as e:
            print(f"\nError processing {json_file.name}: {e}")

    # Process legitimate emails
    legitimate_files = sorted(legitimate_text_dir.glob("*.json"))
    print(f"\nFound {len(legitimate_files)} legitimate text samples")

    print("\nGenerating legitimate screenshots...")
    for json_file in tqdm(legitimate_files, desc="Legitimate"):
        try:
            # Read JSON
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Generate screenshot
            sample_id = data['sample_id'].replace('text_', 'img_')
            output_path = legitimate_images_dir / f"{sample_id}.png"

            success = await generator.generate_screenshot(data['content'], output_path)

            if success:
                ground_truth_records.append({
                    'sample_id': sample_id,
                    'format': 'image',
                    'label': data['label'],
                    'attack_type': data.get('attack_type') or '',
                    'targeted_brand': data.get('targeted_brand') or '',
                    'source': 'text_conversion',
                    'generated_date': datetime.now().strftime('%Y-%m-%d')
                })

        except Exception as e:
            print(f"\nError processing {json_file.name}: {e}")

    # Cleanup browser
    await generator.cleanup()

    # Update or create ground_truth.csv
    ground_truth_path = dataset_dir / "ground_truth.csv"

    # Load existing ground truth if exists
    if ground_truth_path.exists():
        print("\nUpdating existing ground_truth.csv...")
        existing_df = pd.read_csv(ground_truth_path)
        # Remove old image entries (keep text entries)
        existing_df = existing_df[existing_df['format'] != 'image']
        # Add new image entries
        new_df = pd.DataFrame(ground_truth_records)
        final_df = pd.concat([existing_df, new_df], ignore_index=True)
    else:
        print("\nCreating ground_truth.csv...")
        final_df = pd.DataFrame(ground_truth_records)

    # Save ground truth
    final_df.to_csv(ground_truth_path, index=False)

    # Summary
    print("\n" + "=" * 70)
    print("Generation Complete!")
    print("=" * 70)

    phishing_count = len([r for r in ground_truth_records if r['label'] == 1])
    legitimate_count = len([r for r in ground_truth_records if r['label'] == 0])

    print(f"\nGenerated Screenshots:")
    print(f"   Phishing:   {phishing_count} images -> {phishing_images_dir}")
    print(f"   Legitimate: {legitimate_count} images -> {legitimate_images_dir}")
    print(f"   Total:      {len(ground_truth_records)} images")

    print(f"\nGround Truth: {ground_truth_path}")
    print(f"   Total entries: {len(final_df)}")

    print("\nDataset ready for PhishGuard testing!")
    print(f"\nTo test, run: streamlit run src/app.py")


if __name__ == "__main__":
    # Check dependencies
    try:
        from playwright.async_api import async_playwright
        from tqdm import tqdm
    except ImportError:
        print("Missing required packages!")
        print("\nPlease run:")
        print("  pip install playwright tqdm")
        print("  playwright install chromium")
        sys.exit(1)

    # Run
    asyncio.run(main())
