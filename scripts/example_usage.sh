#!/bin/bash
# Example Usage Script for Markdown to PDF Converter
# ==================================================

echo "Markdown to PDF Converter - Example Usage"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Check if requirements are installed
echo "Checking dependencies..."
if ! python3 -c "import markdown, weasyprint, pygments" 2>/dev/null; then
    echo "Installing required packages..."
    pip3 install -r requirements.txt
else
    echo "✓ All dependencies installed"
fi

echo ""
echo "Example 1: Convert all markdown files in workspace root"
echo "--------------------------------------------------------"
echo "Command: python3 md_to_pdf.py"
echo ""
read -p "Run this example? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 md_to_pdf.py
fi

echo ""
echo "Example 2: Convert with verbose logging"
echo "----------------------------------------"
echo "Command: python3 md_to_pdf.py --verbose"
echo ""
read -p "Run this example? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 md_to_pdf.py --verbose
fi

echo ""
echo "Example 3: Custom input and output directories"
echo "-----------------------------------------------"
echo "Command: python3 md_to_pdf.py --input-dir ../duck --output-dir ../pdfs/duck"
echo ""
read -p "Run this example? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 md_to_pdf.py --input-dir ../duck --output-dir ../pdfs/duck
fi

echo ""
echo "=========================================="
echo "Examples complete!"
echo "Check the ../pdfs/ directory for generated PDFs"

