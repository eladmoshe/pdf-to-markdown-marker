# Sample Markdown Document

This is a **sample markdown document** to demonstrate the markdown viewer functionality in the PDF to Markdown Converter application.

## Features Demonstrated

### Text Formatting

- **Bold text** using double asterisks
- *Italic text* using single asterisks
- `Inline code` using backticks
- ~~Strikethrough text~~ using double tildes

### Lists

#### Unordered List
- First item
- Second item
  - Nested item
  - Another nested item
- Third item

#### Ordered List
1. First numbered item
2. Second numbered item
   1. Nested numbered item
   2. Another nested numbered item
3. Third numbered item

### Code Blocks

Here's a JavaScript code example:

```javascript
function greetUser(name) {
  console.log(`Hello, ${name}!`);
  return `Welcome to the PDF to Markdown Converter, ${name}!`;
}

// Usage
const message = greetUser("Developer");
console.log(message);
```

And here's a Python example:

```python
def convert_pdf_to_markdown(pdf_path):
    """
    Convert a PDF file to Markdown format
    """
    try:
        # Process the PDF
        result = process_pdf(pdf_path)
        return result
    except Exception as e:
        print(f"Error converting PDF: {e}")
        return None
```

### Tables

| Feature | Status | Description |
|---------|--------|-------------|
| PDF Upload | ✅ Complete | Upload PDF files for conversion |
| Markdown Output | ✅ Complete | Generate clean markdown |
| Progress Tracking | ✅ Complete | Real-time conversion progress |
| Markdown Viewer | 🚧 New | View and preview markdown files |

### Blockquotes

> This is a blockquote example. It's useful for highlighting important information or quotes from other sources.
> 
> You can have multiple paragraphs in a blockquote by adding a `>` at the beginning of each line.

### Links and Images

- [Visit the GitHub repository](https://github.com/yourusername/PdfToMarkdown)
- [Check out the API documentation](http://localhost:8000/docs)

### Horizontal Rule

---

## Technical Details

### Supported File Types
- **Input**: PDF files (.pdf)
- **Output**: Markdown files (.md, .markdown)

### Key Technologies
- **Backend**: FastAPI, pypdf
- **Frontend**: React, TypeScript, Tailwind CSS
- **Markdown Rendering**: react-markdown with GitHub Flavored Markdown support

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/PdfToMarkdown.git

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install frontend dependencies
cd ../frontend
npm install

# Start the development servers
npm start  # Frontend
uvicorn main:app --reload  # Backend
```

## Conclusion

This markdown viewer provides a beautiful way to preview markdown files with:

1. **Syntax highlighting** for code blocks
2. **Responsive design** that works on all devices
3. **Clean typography** using the Lemonade design system
4. **Interactive elements** like tables and links
5. **File management** with upload, download, and clear functionality

---

*Created with ❤️ by the Lemonade team* 