"""Tiny authored documents. No customer/private material or fetched benchmark."""
import io
import zipfile


def pdf(pages):
    objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids ['+b' '.join(f'{4+2*i} 0 R'.encode() for i in range(len(pages)))+f'] /Count {len(pages)} >>'.encode(),b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>']
    for index,text in enumerate(pages):
        objects.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents {5+2*index} 0 R >>'.encode())
        stream=b'BT /F1 12 Tf 40 740 Td '
        for line in text.splitlines():
            escaped=line.replace('\\','\\\\').replace('(','\\(').replace(')','\\)')
            stream+=('('+escaped+') Tj 0 -18 Td ').encode('cp1252')
        stream+=b'ET';objects.append(f'<< /Length {len(stream)} >>\nstream\n'.encode()+stream+b'\nendstream')
    data=b'%PDF-1.4\n';offsets=[0]
    for index,obj in enumerate(objects,1):offsets.append(len(data));data+=f'{index} 0 obj\n'.encode()+obj+b'\nendobj\n'
    xref=len(data);data+=f'xref\n0 {len(objects)+1}\n0000000000 65535 f \n'.encode()
    for offset in offsets[1:]:data+=f'{offset:010d} 00000 n \n'.encode()
    return data+f'trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode()


def docx(extra='',header=None):
    data=io.BytesIO()
    with zipfile.ZipFile(data,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        archive.writestr('word/document.xml','<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Harbor policy — returns within 30 days. No cash refunds.</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>Tier</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>30 days</w:t></w:r></w:p></w:tc></w:tr></w:tbl>'+extra+'</w:body></w:document>')
        if header:archive.writestr('word/header1.xml',header)
    return data.getvalue()


def scanned_pdf():
    from PIL import Image,ImageDraw,ImageFont
    image=Image.new('RGB',(900,250),'white');draw=ImageDraw.Draw(image)
    draw.multiline_text((30,40),'Harbor scanned policy: returns within 30 days.\nCash refunds are prohibited.\nExceptions require written approval.',font=ImageFont.load_default(size=24),fill='black',spacing=14)
    output=io.BytesIO();image.save(output,format='PDF',resolution=150)
    return output.getvalue()
