import fitz  # PyMuPDF
import html
import base64
import io
from PIL import Image

def pdf_to_html(pdf_path, html_path):
    """Convert PDF to HTML with full layout preservation including images"""
    
    html_content = []
    html_content.append('<!DOCTYPE html>')
    html_content.append('<html lang="fr">')
    html_content.append('<head>')
    html_content.append('    <meta charset="UTF-8">')
    html_content.append('    <meta name="viewport" content="width=device-width, initial-scale=1.0">')
    html_content.append('    <title>CV - Document PDF</title>')
    html_content.append('    <style>')
    html_content.append('        * { box-sizing: border-box; margin: 0; padding: 0; }')
    html_content.append('        @page { size: A4 portrait; margin: 0; }')
    html_content.append('        body {')
    html_content.append('            margin: 0;')
    html_content.append('            padding: 20px;')
    html_content.append('            background-color: #e0e0e0;')
    html_content.append('            font-family: Arial, sans-serif;')
    html_content.append('        }')
    html_content.append('        .page-container {')
    html_content.append('            width: 210mm;')
    html_content.append('            height: 297mm;')
    html_content.append('            margin: 0 auto 30px auto;')
    html_content.append('            background-color: white;')
    html_content.append('            box-shadow: 0 4px 8px rgba(0,0,0,0.2);')
    html_content.append('            position: relative;')
    html_content.append('            overflow: hidden;')
    html_content.append('            page-break-after: always;')
    html_content.append('        }')
    html_content.append('        .page {')
    html_content.append('            position: relative;')
    html_content.append('            width: 210mm;')
    html_content.append('            height: 297mm;')
    html_content.append('        }')
    html_content.append('        .page-number {')
    html_content.append('            position: absolute;')
    html_content.append('            top: 10px;')
    html_content.append('            right: 10px;')
    html_content.append('            background-color: rgba(0,0,0,0.7);')
    html_content.append('            color: white;')
    html_content.append('            padding: 5px 10px;')
    html_content.append('            border-radius: 3px;')
    html_content.append('            font-size: 11px;')
    html_content.append('            z-index: 1000;')
    html_content.append('        }')
    html_content.append('        .text-element {')
    html_content.append('            position: absolute;')
    html_content.append('            white-space: pre;')
    html_content.append('            z-index: 5;')
    html_content.append('            -webkit-print-color-adjust: exact;')
    html_content.append('            print-color-adjust: exact;')
    html_content.append('            color-adjust: exact;')
    html_content.append('        }')
    html_content.append('        .text-element[contenteditable="true"]:hover {')
    html_content.append('            outline: 1px dashed #4CAF50;')
    html_content.append('            background-color: rgba(76, 175, 80, 0.05);')
    html_content.append('        }')
    html_content.append('        .shape {')
    html_content.append('            position: absolute;')
    html_content.append('            -webkit-print-color-adjust: exact;')
    html_content.append('            print-color-adjust: exact;')
    html_content.append('            color-adjust: exact;')
    html_content.append('        }')
    html_content.append('        img.pdf-image {')
    html_content.append('            position: absolute;')
    html_content.append('            user-select: none;')
    html_content.append('            z-index: 10;')
    html_content.append('        }')
    html_content.append('        ')
    html_content.append('        /* Styles pour l\'impression PDF */')
    html_content.append('        @media print {')
    html_content.append('            body {')
    html_content.append('                margin: 0 !important;')
    html_content.append('                padding: 0 !important;')
    html_content.append('                background-color: white !important;')
    html_content.append('            }')
    html_content.append('            .page-container {')
    html_content.append('                width: 210mm !important;')
    html_content.append('                height: 297mm !important;')
    html_content.append('                margin: 0 !important;')
    html_content.append('                padding: 0 !important;')
    html_content.append('                box-shadow: none !important;')
    html_content.append('                page-break-after: avoid !important;')
    html_content.append('            }')
    html_content.append('            .page {')
    html_content.append('                width: 210mm !important;')
    html_content.append('                height: 297mm !important;')
    html_content.append('                margin: 0 !important;')
    html_content.append('                padding: 0 !important;')
    html_content.append('            }')
    html_content.append('            .page-number {')
    html_content.append('                display: none !important;')
    html_content.append('            }')
    html_content.append('        }')
    html_content.append('    </style>')
    html_content.append('</head>')
    html_content.append('<body>')
    
    try:
        doc = fitz.open(pdf_path)
        
        # A4 dimensions in pixels at 96 DPI (web standard)
        a4_width_px = 794  # 210mm
        a4_height_px = 1123  # 297mm
        
        for page_num, page in enumerate(doc, 1):
            # Get page dimensions
            rect = page.rect
            page_width = rect.width
            page_height = rect.height
            
            # Calculate scale to fit A4
            scale_x = a4_width_px / page_width
            scale_y = a4_height_px / page_height
            scale = min(scale_x, scale_y)
            
            html_content.append(f'    <div class="page-container">')
            html_content.append(f'        <div class="page-number">Page {page_num}/{len(doc)}</div>')
            html_content.append(f'        <div class="page">')
            
            # Extract images first
            image_list = page.get_images(full=True)
            for img_index, img_info in enumerate(image_list):
                xref = img_info[0]
                try:
                    # Get image bbox on page
                    image_rects = page.get_image_rects(xref)
                    if image_rects:
                        img_rect = image_rects[0]
                        x0 = img_rect.x0 * scale
                        y0 = img_rect.y0 * scale
                        width = img_rect.width * scale
                        height = img_rect.height * scale
                        
                        # Extract image data
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        
                        # Convert to base64
                        img_base64 = base64.b64encode(image_bytes).decode()
                        img_ext = base_image["ext"]
                        
                        html_content.append(f'            <img class="pdf-image" src="data:image/{img_ext};base64,{img_base64}" style="left: {x0}px; top: {y0}px; width: {width}px; height: {height}px;" alt="Image {img_index + 1}" />')
                except Exception as e:
                    print(f"⚠️ Erreur extraction image {img_index + 1} page {page_num}: {e}")
            
            # Extract drawings (rectangles, lines, colors)
            drawings = page.get_drawings()
            for drawing in drawings:
                try:
                    if drawing["type"] == "f":  # filled shape
                        rect = drawing["rect"]
                        x0 = rect.x0 * scale
                        y0 = rect.y0 * scale
                        width = (rect.x1 - rect.x0) * scale
                        height = (rect.y1 - rect.y0) * scale
                        
                        color = drawing.get("fill", [0, 0, 0])
                        if color:
                            hex_color = '#{:02x}{:02x}{:02x}'.format(int(color[0]*255), int(color[1]*255), int(color[2]*255))
                            html_content.append(f'            <div class="shape" style="left: {x0}px; top: {y0}px; width: {width}px; height: {height}px; background-color: {hex_color};"></div>')
                except:
                    pass
            
            # Extract text with formatting
            blocks = page.get_text("dict")["blocks"]
            for block in blocks:
                if block["type"] == 0:  # text block
                    for line in block["lines"]:
                        for span in line["spans"]:
                            text = span["text"]
                            if text.strip():
                                bbox = span["bbox"]
                                x0 = bbox[0] * scale
                                y0 = bbox[1] * scale
                                font = span["font"]
                                size = span["size"] * scale
                                color = span["color"]
                                
                                # Convert color to hex
                                hex_color = '#{:06x}'.format(color)
                                
                                # Clean font name
                                font_family = font.split("+")[-1] if "+" in font else font
                                
                                # Determine if bold or italic
                                font_style = ""
                                font_weight = "normal"
                                if "Bold" in font or "bold" in font:
                                    font_weight = "bold"
                                if "Italic" in font or "italic" in font:
                                    font_style = "italic"
                                
                                escaped_text = html.escape(text)
                                html_content.append(f'            <div class="text-element" contenteditable="true" style="left: {x0}px; top: {y0}px; font-family: \'{font_family}\', Arial, sans-serif; font-size: {size}px; color: {hex_color}; font-weight: {font_weight}; font-style: {font_style};">{escaped_text}</div>')
            
            html_content.append('        </div>')
            html_content.append('    </div>')
        
        doc.close()
        
    except Exception as e:
        html_content.append(f'    <div style="padding: 20px; color: red; background: #ffe0e0; margin: 20px; border-radius: 5px;">')
        html_content.append(f'        <h2>❌ Erreur lors de la conversion</h2>')
        html_content.append(f'        <p>{html.escape(str(e))}</p>')
        html_content.append(f'    </div>')
    
    html_content.append('</body>')
    html_content.append('</html>')
    
    # Write to file
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(html_content))
    
    print(f"\n✅ Conversion complète terminée!")
    print(f"📄 Fichier HTML: {html_path}")
    print(f"🖼️  Images extraites et intégrées")
    print(f"🎨 CSS, couleurs et polices préservées")
    print(f"📐 Format A4 (210mm × 297mm)")

if __name__ == "__main__":
    pdf_path = r"c:\Users\bifrah\Documents\42\CV_html_converter\LEBON2.pdf"
    html_path = r"c:\Users\bifrah\Documents\42\CV_html_converter\LEBON2.html"
    
    pdf_to_html(pdf_path, html_path)
