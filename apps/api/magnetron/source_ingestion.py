"""Bounded original-document normalization and an IP-pinned HTTPS fetch port.

No network composition is enabled by the local API. Fetch grants, disclosure,
rights and original-source review are separate from these parsing mechanics.
"""
import hashlib
from html.parser import HTMLParser
import http.client
import ipaddress
import socket
import ssl
from urllib.parse import urljoin, urlsplit


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.hidden, self.tags = [], [], 0
    def handle_starttag(self,tag,attrs):
        self.tags+=1
        if self.tags>10000: raise ValueError("HTML structure exceeds parser policy")
        if tag in {'script','style','noscript','template'}: self.hidden.append(tag)
        if not self.hidden and tag in {'p','div','br','li','tr','h1','h2','h3','section','article','footer'}: self.parts.append('\n')
        if not self.hidden and tag in {'td','th'}: self.parts.append('\t')
    def handle_endtag(self,tag):
        if self.hidden and self.hidden[-1]==tag: self.hidden.pop()
        if not self.hidden and tag in {'p','div','li','tr','section','article','footer'}: self.parts.append('\n')
    def handle_data(self,data):
        if not self.hidden: self.parts.append(data)


def normalize_original(raw,kind):
    if not isinstance(raw,bytes) or not 20<=len(raw)<=262144 or b'\x00' in raw: raise ValueError("Original document exceeds the supported byte/type contract")
    text=raw.decode('utf-8-sig',errors='strict')
    if kind=='html':
        parser=_Text(); parser.feed(text); parser.close()
        text=''.join(parser.parts)
    elif kind!='text': raise ValueError("Only bounded UTF-8 text/HTML originals are implemented")
    text='\n'.join(line.strip() for line in text.splitlines() if line.strip())
    if not 20<=len(text)<=24000: raise ValueError("Normalized evidence must fit the reviewed context limit; narrow the source explicitly")
    return {'text':text,'original_sha256':hashlib.sha256(raw).hexdigest(),'normalized_sha256':hashlib.sha256(text.encode()).hexdigest(),
        'parser':'bounded-html-text-v1' if kind=='html' else 'bounded-utf8-v1','offset_basis':'normalized_text_not_original_html_bytes','semantic_fidelity':'not_qualified'}


def public_url(url,allowed_domains):
    parts=urlsplit(url)
    host=(parts.hostname or '').casefold()
    if parts.scheme!='https' or parts.username or parts.password or parts.fragment or parts.port not in (None,443) or len(url)>2000:
        raise ValueError("Only allowlisted HTTPS sources without credentials/fragments are accepted")
    try: ipaddress.ip_address(host)
    except ValueError: pass
    else: raise ValueError("IP-literal sources are not allowed")
    if not any(host==d or host.endswith('.'+d) for d in allowed_domains): raise ValueError("Source domain is not approved")
    return parts,host


class _PinnedHTTPS(http.client.HTTPSConnection):
    def __init__(self,host,ip):
        super().__init__(host,timeout=8,context=ssl.create_default_context())
        self.pinned_ip=ip
    def connect(self):
        # Connect to the already validated IP; preserve the original TLS hostname.
        sock=socket.create_connection((self.pinned_ip,443),timeout=self.timeout)
        self.sock=self._context.wrap_socket(sock,server_hostname=self.host)


class PublicHTTPSFetcher:
    def __init__(self,resolver=socket.getaddrinfo,connection_factory=_PinnedHTTPS):
        self.resolver,self.connection_factory=resolver,connection_factory

    def fetch(self,url,allowed_domains):
        visited=[]
        for _ in range(4):
            parts,host=public_url(url,allowed_domains)
            addresses={entry[4][0] for entry in self.resolver(host,443,type=socket.SOCK_STREAM)}
            if not addresses or len(addresses)>8 or any(not ipaddress.ip_address(ip).is_global for ip in addresses):
                raise ValueError("Source DNS includes a nonpublic or excessive address set")
            connection=self.connection_factory(host,sorted(addresses)[0])
            try:
                path=parts.path or '/'
                if parts.query: path+='?'+parts.query
                connection.request('GET',path,headers={'Host':host,'Accept':'text/html,text/plain','Accept-Encoding':'identity','User-Agent':'Magnetron-source-review/1.0'})
                response=connection.getresponse()
                if sum(len(k)+len(v) for k,v in response.getheaders())>16384: raise ValueError("Source headers exceed policy")
                if response.status in {301,302,303,307,308}:
                    location=response.getheader('Location')
                    if not location: raise ValueError("Redirect has no location")
                    visited.append(url); url=urljoin(url,location); continue
                mime=(response.getheader('Content-Type') or '').split(';')[0].lower()
                if response.status!=200 or mime not in {'text/html','text/plain'} or response.getheader('Content-Encoding') not in (None,'identity'):
                    raise ValueError("Unsupported source status, encoding or media type")
                raw=response.read(262145)
                if len(raw)>262144: raise ValueError("Source body exceeds acquisition policy")
                return {'url':url,'redirects':visited,'raw':raw,'kind':'html' if mime=='text/html' else 'text'}
            finally: connection.close()
        raise ValueError("Source redirect limit exceeded")
