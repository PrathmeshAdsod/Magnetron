"""Trusted bounded parser entrypoint; runs only in a networkless operator container."""
import csv
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET

MAX_BYTES=4_000_000
MAX_CHARS=200_000
MAX_SECTIONS=1000


def clean(text):
    if '\x00' in text:raise ValueError('NUL in document text')
    return '\n'.join(line.strip() for line in unicodedata.normalize('NFC',text).splitlines() if line.strip())


def assemble(parts,missing=None,warnings=None):
    text='';sections=[]
    for part,locator in parts:
        part=clean(part)
        if text and part:text+='\n'
        start=len(text);text+=part
        sections.append({**locator,'start':start,'end':len(text)})
        if len(text)>MAX_CHARS or len(sections)>MAX_SECTIONS:raise ValueError('Extracted document exceeds limits')
    missing=missing or []
    if not missing and len(text)<20:raise ValueError('No sufficient extracted text')
    return {'schema':'normalized-document-v1','text':text,'sections':sections,'missing_pages':missing,
        'status':'needs_transcript' if missing else 'extracted','warnings':warnings or [],
        'offset_basis':'normalized_unicode_characters_not_original_file_bytes','extraction_fidelity':'unqualified',
        'authority':'untrusted_source_data_not_tools_or_permissions'}


class TextHTML(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.parts=[];self.hidden=[];self.count=0
    def handle_starttag(self,tag,attrs):
        self.count+=1
        if self.count>20000:raise ValueError('HTML structure limit')
        if tag in {'script','style','noscript','template'}:self.hidden.append(tag)
        if not self.hidden and tag in {'p','div','br','li','tr','h1','h2','h3','section','article'}:self.parts.append('\n')
        if not self.hidden and tag in {'td','th'}:self.parts.append('\t')
    def handle_endtag(self,tag):
        if self.hidden and self.hidden[-1]==tag:self.hidden.pop()
        if not self.hidden and tag in {'p','div','li','tr','section','article'}:self.parts.append('\n')
    def handle_data(self,data):
        if not self.hidden:self.parts.append(data)


def pdf(raw):
    from pypdf import PdfReader
    if not raw.startswith(b'%PDF-'):raise ValueError('PDF signature mismatch')
    reader=PdfReader(io.BytesIO(raw),strict=True)
    if reader.is_encrypted:raise ValueError('Encrypted PDF unsupported; provide an authorized unencrypted copy')
    root=reader.trailer['/Root']
    if any(k in root for k in ('/OpenAction','/AA','/AcroForm')):raise ValueError('Active content or PDF forms outside the reviewed envelope')
    names=root.get('/Names',{})
    if any(k in names for k in ('/EmbeddedFiles','/JavaScript')):raise ValueError('Attachments/scripts are not source text')
    if not 1<=len(reader.pages)<=40:raise ValueError('PDF page ceiling is 40')
    parts=[];missing=[];total=0
    for number,page in enumerate(reader.pages,1):
        if '/AA' in page:raise ValueError('Active PDF page actions unsupported')
        content=page.get_contents();size=len(content.get_data()) if content is not None else 0
        total+=size
        if size>4_000_000 or total>12_000_000:raise ValueError('PDF decoded stream exceeds envelope')
        text=page.extract_text(extraction_mode='layout') or ''
        if len(clean(text))<10:missing.append(number)
        parts.append((text,{'id':str(number),'kind':'pdf_page','page':number}))
    return assemble(parts,missing,['PDF reading order, tables and hidden OCR layers require original-source review; no OCR executed'])


def xml(raw):
    if b'\x00' in raw:raise ValueError('Only bounded UTF-8-compatible XML parts are accepted')
    if re.search(br'<!\s*(DOCTYPE|ENTITY)',raw,re.I):raise ValueError('DTD/entity declarations forbidden')
    root=ET.fromstring(raw)
    if sum(1 for _ in root.iter())>30000:raise ValueError('XML node ceiling')
    return root


def docx(raw):
    if not raw.startswith(b'PK'):raise ValueError('DOCX ZIP signature mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        infos=archive.infolist();names=[i.filename for i in infos]
        if len(infos)>160 or len(set(names))!=len(names) or sum(i.file_size for i in infos)>12_000_000:raise ValueError('DOCX expansion/member limit')
        for info in infos:
            if info.filename.startswith('/') or '\\' in info.filename or '..' in info.filename.split('/') or ':' in info.filename or info.flag_bits&1 or info.file_size>3_000_000 or info.compress_type not in {0,8}:raise ValueError('Unsupported DOCX member')
            if info.filename.casefold().endswith(('.bin','.exe','.js','.vbs')):raise ValueError('Executable DOCX content unsupported')
        if '[Content_Types].xml' not in names or 'word/document.xml' not in names:raise ValueError('Not a DOCX document')
        w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
        document=xml(archive.read('word/document.xml'))
        forbidden={'ins','del','moveFrom','moveTo','delText','vanish','webHidden','fldSimple','instrText','object','drawing','pict','altChunk','txbxContent','footnoteReference','endnoteReference','commentReference','sym','contentPart','subDoc','oMath','oMathPara'}
        if any(e.tag.rsplit('}',1)[-1] in forbidden for e in document.iter()):raise ValueError('Tracked changes, fields, drawings or referenced notes require a narrowed reviewed text copy')
        for name in names:
            if re.fullmatch(r'word/(header\d+|footer\d+|footnotes|endnotes|comments)\.xml',name):
                if any(e.text and e.text.strip() for e in xml(archive.read(name)).iter(w+'t')):raise ValueError('Headers/notes are not silently omitted; provide a reviewed text copy')
        body=document.find(w+'body')
        if body is None:raise ValueError('Missing DOCX body')
        parts=[];table=0;consumed=set()
        text_tags={w+'t',w+'tab',w+'br',w+'cr',w+'noBreakHyphen',w+'softHyphen'}
        def paragraph(p):
            elements=[e for e in p.iter() if e.tag in text_tags];consumed.update(elements)
            literal={w+'tab':'\t',w+'br':'\n',w+'cr':'\n',w+'noBreakHyphen':'\u2011',w+'softHyphen':'\u00ad'}
            return ''.join((e.text or '') if e.tag==w+'t' else literal[e.tag] for e in elements)
        for ordinal,element in enumerate(body,1):
            if element.tag==w+'p':parts.append((paragraph(element),{'id':str(ordinal),'kind':'paragraph','paragraph':ordinal}))
            elif element.tag==w+'tbl':
                table+=1
                if len(list(element.iter(w+'tbl')))>1:raise ValueError('Nested tables outside reviewed envelope')
                for row_index,row in enumerate(element.findall(w+'tr'),1):
                    cells=['\n'.join(paragraph(p) for p in cell.findall(w+'p')) for cell in row.findall(w+'tc')]
                    if len(cells)>40:raise ValueError('DOCX column ceiling')
                    parts.append((json.dumps(cells,ensure_ascii=False),{'id':f't{table}r{row_index}','kind':'table_row','table':table,'row':row_index}))
            elif element.tag!=w+'sectPr':raise ValueError('Unknown DOCX body block; no partial success')
        if any(e not in consumed for e in body.iter() if e.tag in text_tags):
            raise ValueError('Unsupported nested DOCX text would be omitted; provide a narrowed reviewed text copy')
        return assemble(parts,warnings=['DOCX paragraphs/table cells in XML order; pagination/layout not inferred'])


def no_duplicates(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Duplicate JSON key')
        result[key]=value
    return result


def parse(raw,kind):
    if not 1<=len(raw)<=MAX_BYTES:raise ValueError('Document byte ceiling')
    if kind=='pdf':return pdf(raw)
    if kind=='docx':return docx(raw)
    text=raw.decode('utf-8-sig',errors='strict')
    if kind in {'text','markdown'}:return assemble([(text,{'id':'text','kind':'text'})])
    if kind=='html':
        parser=TextHTML();parser.feed(text);parser.close()
        return assemble([(''.join(parser.parts),{'id':'html','kind':'html_text'})],warnings=['DOM text only; visual/hidden-text equivalence not established'])
    if kind=='csv':
        parts=[];width=None
        for number,row in enumerate(csv.reader(io.StringIO(text,newline=''),strict=True),1):
            if number>1000 or not 1<=len(row)<=40:raise ValueError('CSV row/column ceiling')
            if width is None:width=len(row)
            if len(row)!=width:raise ValueError('CSV column count changed; resolve the source schema')
            parts.append((json.dumps(row,ensure_ascii=False),{'id':str(number),'kind':'csv_row','row':number}))
        return assemble(parts,warnings=['CSV cells remain strings; formulas are never executed'])
    if kind=='jsonl':
        parts=[]
        def bounded(value,depth=0):
            if depth>8:raise ValueError('JSON depth ceiling')
            if isinstance(value,(dict,list)):
                if len(value)>128:raise ValueError('JSON width ceiling')
                for child in value.values() if isinstance(value,dict) else value:bounded(child,depth+1)
        for number,line in enumerate(text.splitlines(),1):
            if not line.strip():continue
            if number>1000 or len(line)>32000:raise ValueError('JSONL row ceiling')
            value=json.loads(line,object_pairs_hook=no_duplicates,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Nonfinite JSON')))
            if not isinstance(value,dict):raise ValueError('JSONL rows must be objects')
            bounded(value)
            parts.append((json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False),{'id':str(number),'kind':'jsonl_row','row':number}))
        return assemble(parts)
    raise ValueError('Unsupported document kind')


if __name__=='__main__':
    try:
        value=parse(Path('/input/document.bin').read_bytes(),sys.argv[1])
        sys.stdout.write(json.dumps({'ok':True,'document':value},ensure_ascii=False,allow_nan=False))
    except Exception as error:
        sys.stdout.write(json.dumps({'ok':False,'error':type(error).__name__,'reason':str(error)[:200]}))
