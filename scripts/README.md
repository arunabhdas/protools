# Scripts Directory

This directory contains utility scripts for the Drivewyze project.

---

## Markdown to PDF Converter

### Overview

`md_to_pdf.py` converts Markdown files to professionally formatted PDF documents with syntax-highlighted code blocks.

**Features:**
- ✨ Professional typography and layout
- 🎨 Syntax highlighting for code blocks (Monokai theme)
- 📄 Page numbers and headers
- 📑 Table of contents generation
- 📊 Support for tables, lists, and blockquotes
- 🔗 Clickable links
- 📐 Optimized for printing (Letter size)

---

### Installation

**1. Install Python dependencies:**

```bash
cd scripts
pip install -r requirements.txt
```

**2. System dependencies (macOS):**

WeasyPrint requires some system libraries:

```bash
# Install Cairo and related libraries
brew install cairo pango gdk-pixbuf libffi
```

**For other platforms:**
- **Ubuntu/Debian:** `sudo apt-get install python3-pip python3-cffi python3-brotli libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0`
- **Windows:** See [WeasyPrint Windows installation guide](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows)

---

### Usage

**Basic usage (convert all .md files in workspace root):**

```bash
cd scripts
python md_to_pdf.py
```

This will:
- Find all `.md` files in the parent directory (workspace root)
- Convert them to PDF
- Save PDFs to `../pdfs/` directory

**Specify custom directories:**

```bash
python md_to_pdf.py --input-dir /path/to/markdown --output-dir /path/to/pdfs
```

**Enable verbose logging:**

```bash
python md_to_pdf.py --verbose
```

**Get help:**

```bash
python md_to_pdf.py --help
```

---

### Examples

**Example 1: Convert workspace documentation**

```bash
cd /Users/coder/repos/bestpass/githubworkspace/scripts
python md_to_pdf.py
```

**Output:**
```
======================================================================
Markdown to PDF Converter
======================================================================
Input directory:  /Users/coder/repos/bestpass/githubworkspace
Output directory: /Users/coder/repos/bestpass/githubworkspace/pdfs
Timestamp:        2025-11-06 10:30:00
======================================================================

2025-11-06 10:30:00 - INFO - Output directory: ../pdfs
2025-11-06 10:30:00 - INFO - Found 6 markdown files
2025-11-06 10:30:00 - INFO - Starting conversion of 6 files...
----------------------------------------------------------------------
2025-11-06 10:30:01 - INFO - Converting: BUILD-AAR.md
2025-11-06 10:30:03 - INFO - ✓ Created: BUILD-AAR.pdf (234.5 KB)
2025-11-06 10:30:03 - INFO - Converting: DOCUMENTATION.md
2025-11-06 10:30:06 - INFO - ✓ Created: DOCUMENTATION.pdf (456.2 KB)
...
----------------------------------------------------------------------
2025-11-06 10:30:15 - INFO - Conversion complete!
2025-11-06 10:30:15 - INFO -   Total:   6
2025-11-06 10:30:15 - INFO -   Success: 6
2025-11-06 10:30:15 - INFO -   Failed:  0
```

**Example 2: Convert with verbose logging**

```bash
python md_to_pdf.py --verbose
```

Shows detailed debug information including markdown parsing and PDF rendering steps.

---

### Output

The script creates PDF files with the following features:

**Page Layout:**
- Letter size (8.5" × 11")
- 1" top/bottom margins, 0.75" left/right margins
- Page numbers at bottom center
- Document title in header

**Typography:**
- Body text: Georgia, 11pt, justified
- Headings: Helvetica, bold, various sizes
- Code: Courier New, 9pt, dark theme

**Code Blocks:**
- Monokai color scheme (dark background)
- Automatic language detection
- Proper indentation preservation
- Horizontal scrolling for long lines

**Tables:**
- Bordered cells
- Header row styling
- Alternating row colors

---

### Generated PDFs

After running the script, you'll find PDFs in the output directory:

```
pdfs/
├── BUILD-AAR.pdf
├── DOCUMENTATION.pdf
├── PARTNER-DOCUMENTATION.pdf
├── PLAT-1726.pdf
├── POTENTIAL-ARCHITECTURE-OPTIONS.pdf
└── SETUP-MAC-ENV.pdf
```

Each PDF includes:
- Professional formatting
- Syntax-highlighted code blocks
- Clickable table of contents (if headings are present)
- Page numbers
- Proper typography for print or digital viewing

---

### Troubleshooting

**Issue: "ImportError: No module named 'weasyprint'"**

**Solution:**
```bash
pip install -r requirements.txt
```

---

**Issue: "OSError: cannot load library 'gobject-2.0-0'"**

**Solution (macOS):**
```bash
brew install cairo pango gdk-pixbuf libffi
```

**Solution (Ubuntu/Debian):**
```bash
sudo apt-get install libpango-1.0-0 libpangoft2-1.0-0
```

---

**Issue: "RuntimeError: Pango requires Pango headers"**

**Solution:**
Reinstall pycairo with proper system dependencies:
```bash
# macOS
brew install cairo
pip install --force-reinstall pycairo

# Ubuntu/Debian
sudo apt-get install libcairo2-dev
pip install --force-reinstall pycairo
```

---

**Issue: Code blocks not syntax-highlighted**

**Solution:**
Install Pygments:
```bash
pip install pygments
```

---

**Issue: PDF too large**

**Cause:** Large embedded images

**Solution:**
Optimize images before conversion or adjust image size in markdown:
```markdown
![Image](image.png){width=50%}
```

---

### Customization

You can customize the PDF appearance by modifying the CSS in `md_to_pdf.py`:

**Change code block theme:**
```python
# In get_css_styles() method, change:
formatter = HtmlFormatter(style='monokai')

# To another theme:
formatter = HtmlFormatter(style='github-dark')
# Options: monokai, github-dark, dracula, vim, vs, etc.
```

**Change page size:**
```css
@page {
    size: A4;  /* or Letter, Legal, etc. */
}
```

**Change fonts:**
```css
body {
    font-family: 'Arial', sans-serif;
    font-size: 12pt;
}
```

---

### Performance

**Typical conversion times:**

| Document Size | Pages | Time   |
|---------------|-------|--------|
| Small (< 50 KB) | 1-10  | 1-3s   |
| Medium (50-200 KB) | 10-50 | 3-10s  |
| Large (> 200 KB) | 50+   | 10-30s |

**Tips for faster conversion:**
- Reduce image sizes
- Minimize complex tables
- Use simpler markdown features

---

### Known Limitations

1. **Mathematical equations:** LaTeX/MathJax not supported (use images instead)
2. **Interactive elements:** HTML forms, JavaScript won't work in PDF
3. **Custom HTML:** Some complex HTML may not render perfectly
4. **Mermaid diagrams:** Not supported (convert to images first)
5. **Very long code blocks:** May cause page break issues

---

### Future Improvements

Potential enhancements for future versions:

- [ ] Support for MathJax/LaTeX equations
- [ ] Multiple theme options (light/dark)
- [ ] Custom cover page generation
- [ ] Watermark support
- [ ] Batch processing with parallel conversion
- [ ] Configuration file support (YAML/JSON)
- [ ] Support for Mermaid diagrams
- [ ] Automatic image optimization

---

## Other Scripts

*Additional scripts will be documented here as they are added.*

---

## Contributing

When adding new scripts to this directory:

1. Add clear docstrings and comments
2. Include usage examples
3. List dependencies in `requirements.txt`
4. Update this README
5. Follow Python PEP 8 style guide

---

*Last Updated: November 6, 2025*

