# Quick Start: Markdown to PDF Converter

Get started in 3 easy steps!

---

## Step 1: Install Dependencies

```bash
cd /Users/coder/repos/bestpass/githubworkspace/scripts

# Install Python packages
pip3 install -r requirements.txt

# Install system dependencies (macOS)
brew install cairo pango gdk-pixbuf libffi
```

**For Ubuntu/Debian:**
```bash
sudo apt-get install python3-pip python3-cffi libpango-1.0-0 libpangoft2-1.0-0
pip3 install -r requirements.txt
```

---

## Step 2: Convert Your Markdown Files

**Option A: Convert all .md files in workspace root**
```bash
python3 md_to_pdf.py
```

**Option B: Specify directories**
```bash
python3 md_to_pdf.py --input-dir /path/to/markdown --output-dir /path/to/pdfs
```

**Option C: Use the example script**
```bash
./example_usage.sh
```

---

## Step 3: View Your PDFs

PDFs are saved to `../pdfs/` by default.

```bash
# Open PDFs directory
open ../pdfs

# Or open a specific PDF
open ../pdfs/DOCUMENTATION.pdf
```

---

## That's It! 🎉

Your markdown files are now professionally formatted PDFs with:
- ✅ Syntax-highlighted code blocks
- ✅ Beautiful typography
- ✅ Page numbers
- ✅ Table of contents
- ✅ Print-ready formatting

---

## Common Issues

**"No module named 'weasyprint'"**
```bash
pip3 install -r requirements.txt
```

**"cannot load library 'gobject-2.0-0'"**
```bash
brew install cairo pango gdk-pixbuf
```

**Need help?**
```bash
python3 md_to_pdf.py --help
```

---

## Current Workspace Files

The following markdown files will be converted:

- `BUILD-AAR.md` - Building the Android client library
- `DOCUMENTATION.md` - System architecture and developer docs
- `PARTNER-DOCUMENTATION.md` - Partner integration guide
- `PLAT-1726.md` - Ticket implementation guide
- `POTENTIAL-ARCHITECTURE-OPTIONS.md` - Architecture analysis
- `SETUP-MAC-ENV.md` - Local environment setup

Each will become a beautifully formatted PDF! 📄✨

