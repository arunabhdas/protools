#!/usr/bin/env python3
"""
Markdown to PDF Converter
==========================

This script converts Markdown files in the workspace root directory to
professionally formatted PDF documents with syntax-highlighted code blocks.

Features:
- Converts all .md files in the specified directory
- Syntax highlighting for code blocks using Pygments
- Professional styling with proper typography
- Table of contents for documents
- Page numbers and headers
- Support for tables, lists, and other markdown features

Usage:
    python md_to_pdf.py [--input-dir DIR] [--output-dir DIR] [--verbose]

Author: Platform Team
Date: November 6, 2025
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime

# Import required libraries for markdown and PDF conversion
try:
    import markdown
    from markdown.extensions import codehilite, tables, toc, fenced_code
    from weasyprint import HTML, CSS
    from pygments.formatters import HtmlFormatter
except ImportError as e:
    print(f"Error: Required package not found: {e}")
    print("Please install required packages: pip install -r requirements.txt")
    sys.exit(1)


class MarkdownToPDFConverter:
    """
    Converts Markdown files to PDF with professional formatting.
    """

    def __init__(self, input_dir: str, output_dir: str, verbose: bool = False):
        """
        Initialize the converter.

        Args:
            input_dir: Directory containing markdown files
            output_dir: Directory where PDFs will be saved
            verbose: Enable verbose logging
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.verbose = verbose

        # Configure logging
        log_level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)

        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logger.info(f"Output directory: {self.output_dir}")

    def get_markdown_files(self) -> List[Path]:
        """
        Get all markdown files in the input directory.

        Returns:
            List of Path objects for markdown files
        """
        md_files = list(self.input_dir.glob("*.md"))
        self.logger.info(f"Found {len(md_files)} markdown files")
        return sorted(md_files)

    def get_css_styles(self) -> str:
        """
        Get CSS styles for professional PDF formatting.

        Returns:
            CSS string with styles for the PDF
        """
        # Get Pygments CSS for syntax highlighting
        formatter = HtmlFormatter(style='monokai')
        pygments_css = formatter.get_style_defs('.codehilite')

        # Custom CSS for professional document styling
        custom_css = """
        @page {
            size: Letter;
            margin: 1in 0.75in;

            @top-center {
                content: string(chapter);
                font-family: 'Helvetica', sans-serif;
                font-size: 10pt;
                color: #666;
            }

            @bottom-center {
                content: "Page " counter(page) " of " counter(pages);
                font-family: 'Helvetica', sans-serif;
                font-size: 9pt;
                color: #666;
            }
        }

        body {
            font-family: 'Georgia', 'Times New Roman', serif;
            font-size: 11pt;
            line-height: 1.6;
            color: #333;
            max-width: 100%;
        }

        h1 {
            font-family: 'Helvetica', sans-serif;
            font-size: 24pt;
            font-weight: bold;
            color: #1a1a1a;
            margin-top: 0;
            margin-bottom: 24pt;
            border-bottom: 3px solid #0066cc;
            padding-bottom: 8pt;
            page-break-after: avoid;
            string-set: chapter content();
        }

        h2 {
            font-family: 'Helvetica', sans-serif;
            font-size: 18pt;
            font-weight: bold;
            color: #2a2a2a;
            margin-top: 24pt;
            margin-bottom: 12pt;
            border-bottom: 2px solid #0066cc;
            padding-bottom: 6pt;
            page-break-after: avoid;
        }

        h3 {
            font-family: 'Helvetica', sans-serif;
            font-size: 14pt;
            font-weight: bold;
            color: #3a3a3a;
            margin-top: 18pt;
            margin-bottom: 9pt;
            page-break-after: avoid;
        }

        h4, h5, h6 {
            font-family: 'Helvetica', sans-serif;
            font-weight: bold;
            color: #4a4a4a;
            margin-top: 12pt;
            margin-bottom: 6pt;
            page-break-after: avoid;
        }

        p {
            margin-top: 0;
            margin-bottom: 10pt;
            text-align: justify;
            orphans: 3;
            widows: 3;
        }

        code {
            font-family: 'Courier New', 'Consolas', monospace;
            font-size: 9.5pt;
            background-color: #f5f5f5;
            padding: 2px 4px;
            border-radius: 3px;
            color: #c7254e;
        }

        pre {
            font-family: 'Courier New', 'Consolas', monospace;
            font-size: 9pt;
            background-color: #272822;
            color: #f8f8f2;
            padding: 12pt;
            border-radius: 4px;
            overflow-x: auto;
            margin: 12pt 0;
            line-height: 1.4;
            page-break-inside: avoid;
        }

        pre code {
            background-color: transparent;
            padding: 0;
            color: inherit;
            font-size: inherit;
        }

        .codehilite {
            background-color: #272822;
            border-radius: 4px;
            padding: 12pt;
            margin: 12pt 0;
            page-break-inside: avoid;
        }

        .codehilite pre {
            background-color: transparent;
            padding: 0;
            margin: 0;
        }

        ul, ol {
            margin-top: 0;
            margin-bottom: 10pt;
            padding-left: 30pt;
        }

        li {
            margin-bottom: 4pt;
        }

        table {
            border-collapse: collapse;
            width: 100%;
            margin: 12pt 0;
            page-break-inside: avoid;
        }

        th, td {
            border: 1px solid #ddd;
            padding: 8pt;
            text-align: left;
        }

        th {
            background-color: #f5f5f5;
            font-weight: bold;
            font-family: 'Helvetica', sans-serif;
        }

        tr:nth-child(even) {
            background-color: #fafafa;
        }

        blockquote {
            margin: 12pt 0;
            padding: 8pt 16pt;
            border-left: 4px solid #0066cc;
            background-color: #f9f9f9;
            font-style: italic;
            color: #555;
        }

        a {
            color: #0066cc;
            text-decoration: none;
        }

        a:hover {
            text-decoration: underline;
        }

        hr {
            border: none;
            border-top: 2px solid #ddd;
            margin: 24pt 0;
        }

        .toc {
            background-color: #f5f5f5;
            padding: 16pt;
            border-radius: 4px;
            margin-bottom: 24pt;
            page-break-after: always;
        }

        .toc h2 {
            margin-top: 0;
            border-bottom: none;
        }

        .toc ul {
            list-style-type: none;
            padding-left: 0;
        }

        .toc ul ul {
            padding-left: 20pt;
        }

        .toc a {
            color: #333;
        }

        img {
            max-width: 100%;
            height: auto;
        }

        /* Checkboxes for task lists */
        .task-list-item {
            list-style-type: none;
        }

        .task-list-item input[type="checkbox"] {
            margin-right: 6pt;
        }
        """

        return custom_css + "\n\n" + pygments_css

    def markdown_to_html(self, md_content: str, title: str) -> str:
        """
        Convert markdown content to HTML with syntax highlighting.

        Args:
            md_content: Markdown content string
            title: Document title

        Returns:
            HTML string with styling
        """
        # Configure markdown extensions
        extensions = [
            'fenced_code',  # Support for ```code blocks```
            'codehilite',   # Syntax highlighting
            'tables',       # Support for tables
            'toc',          # Table of contents
            'nl2br',        # Newline to <br>
            'sane_lists',   # Better list handling
        ]

        # Configure extension settings
        extension_configs = {
            'codehilite': {
                'css_class': 'codehilite',
                'linenums': False,
                'guess_lang': True,
            },
            'toc': {
                'title': 'Table of Contents',
                'toc_depth': 3,
            }
        }

        # Convert markdown to HTML
        md = markdown.Markdown(
            extensions=extensions,
            extension_configs=extension_configs
        )
        html_content = md.convert(md_content)

        # Build complete HTML document
        html_doc = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>{title}</title>
        </head>
        <body>
            <h1>{title}</h1>
            {html_content}
        </body>
        </html>
        """

        return html_doc

    def convert_file(self, md_file: Path) -> Optional[Path]:
        """
        Convert a single markdown file to PDF.

        Args:
            md_file: Path to markdown file

        Returns:
            Path to generated PDF file, or None if conversion failed
        """
        try:
            self.logger.info(f"Converting: {md_file.name}")

            # Read markdown content
            with open(md_file, 'r', encoding='utf-8') as f:
                md_content = f.read()

            # Generate title from filename
            title = md_file.stem.replace('-', ' ').replace('_', ' ').title()

            # Convert to HTML
            html_content = self.markdown_to_html(md_content, title)

            # Prepare output path
            pdf_file = self.output_dir / f"{md_file.stem}.pdf"

            # Get CSS styles
            css_styles = self.get_css_styles()

            # Convert HTML to PDF using WeasyPrint
            HTML(string=html_content).write_pdf(
                pdf_file,
                stylesheets=[CSS(string=css_styles)]
            )

            # Get file size for logging
            file_size = pdf_file.stat().st_size / 1024  # KB
            self.logger.info(f"✓ Created: {pdf_file.name} ({file_size:.1f} KB)")

            return pdf_file

        except Exception as e:
            self.logger.error(f"✗ Failed to convert {md_file.name}: {e}")
            if self.verbose:
                import traceback
                traceback.print_exc()
            return None

    def convert_all(self) -> dict:
        """
        Convert all markdown files in the input directory.

        Returns:
            Dictionary with conversion statistics
        """
        md_files = self.get_markdown_files()

        if not md_files:
            self.logger.warning("No markdown files found to convert")
            return {'total': 0, 'success': 0, 'failed': 0}

        self.logger.info(f"Starting conversion of {len(md_files)} files...")
        print("-" * 70)

        success_count = 0
        failed_count = 0

        for md_file in md_files:
            pdf_file = self.convert_file(md_file)
            if pdf_file:
                success_count += 1
            else:
                failed_count += 1

        print("-" * 70)
        self.logger.info(f"Conversion complete!")
        self.logger.info(f"  Total:   {len(md_files)}")
        self.logger.info(f"  Success: {success_count}")
        self.logger.info(f"  Failed:  {failed_count}")

        return {
            'total': len(md_files),
            'success': success_count,
            'failed': failed_count
        }


def main():
    """
    Main entry point for the script.
    """
    parser = argparse.ArgumentParser(
        description='Convert Markdown files to professionally formatted PDFs',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert all .md files in current directory
  python md_to_pdf.py

  # Specify input and output directories
  python md_to_pdf.py --input-dir /path/to/markdown --output-dir /path/to/pdfs

  # Enable verbose output
  python md_to_pdf.py --verbose
        """
    )

    parser.add_argument(
        '--input-dir',
        type=str,
        default='..',  # Default to parent directory (workspace root)
        help='Directory containing markdown files (default: parent directory)'
    )

    parser.add_argument(
        '--output-dir',
        type=str,
        default='../pdfs',  # Default to pdfs folder in workspace root
        help='Directory to save PDF files (default: ../pdfs)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 1.0.0'
    )

    args = parser.parse_args()

    # Print header
    print("=" * 70)
    print("Markdown to PDF Converter")
    print("=" * 70)
    print(f"Input directory:  {Path(args.input_dir).resolve()}")
    print(f"Output directory: {Path(args.output_dir).resolve()}")
    print(f"Timestamp:        {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print()

    # Create converter and run conversion
    converter = MarkdownToPDFConverter(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        verbose=args.verbose
    )

    stats = converter.convert_all()

    # Exit with appropriate code
    if stats['failed'] > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()

