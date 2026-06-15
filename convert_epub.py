"""
EPUB → TXT 转换脚本
用法: python convert_epub.py <input.epub> [output.txt]
"""
import sys, os, re, ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup

def convert_epub_to_txt(epub_path, output_path=None):
    if not os.path.exists(epub_path):
        print(f"Error: file not found: {epub_path}")
        return None

    if output_path is None:
        base = os.path.splitext(os.path.basename(epub_path))[0]
        # Clean up garbled filenames - keep only ascii-safe base
        clean_name = re.sub(r'[^\w\u4e00-\u9fff\-]', '_', base)
        output_path = os.path.join(os.path.dirname(epub_path), f"{clean_name}.txt")

    print(f"Converting: {epub_path}")
    book = epub.read_epub(epub_path)
    texts = []
    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            soup = BeautifulSoup(item.get_content(), 'html.parser')
            for tag in soup(['script', 'style', 'nav']):
                tag.decompose()
            text = re.sub(r'\s+', ' ', soup.get_text()).strip()
            if text:
                texts.append(text)

    content = '\n\n'.join(texts)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)

    size_kb = len(content) / 1024
    print(f"Done: {output_path} ({size_kb:.1f} KB, {len(texts)} sections)")
    return output_path

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python convert_epub.py <input.epub> [output.txt]")
        sys.exit(1)
    convert_epub_to_txt(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
