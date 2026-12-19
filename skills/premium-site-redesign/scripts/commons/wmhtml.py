"""Wikimedia Commons without the API (the API often answers 429 / search busy).

fetch(url, out) downloads with backoff; cat(name) parses a category page into
(subcategories, [(File:title, thumb url)]).  usage: python wmhtml.py 'Category' ...
"""
import subprocess, re, time, html, urllib.parse, sys, os, json
UA = "CarPhotoResearch/1.0 (static site build)"
def fetch(url, out=None, tries=3):
    for i in range(tries):
        args=['curl','-s','-w','\n%{http_code}','-A',UA,url]
        if out: args=['curl','-s','-o',out,'-w','%{http_code}','-A',UA,url]
        r=subprocess.run(args,capture_output=True,text=True)
        if out:
            if r.stdout=='200': return True
        else:
            body,code=r.stdout.rsplit('\n',1)
            if code=='200': return body
        time.sleep(8*(i+1))
    return None if not out else False
def cat(name):
    u='https://commons.wikimedia.org/wiki/Category:'+urllib.parse.quote(name.replace(' ','_'))
    h=fetch(u) or ''
    subs=[]
    m=re.search(r'id="mw-subcategories"(.*?)(id="mw-category-media"|id="mw-pages"|$)',h,re.S)
    if m: subs=sorted(set(urllib.parse.unquote(x).replace('_',' ') for x in re.findall(r'href="/wiki/Category:([^"#?]+)"',m.group(1))))
    files=[]
    m=re.search(r'id="mw-category-media"(.*)',h,re.S)
    if m:
        for f,src in re.findall(r'<a href="/wiki/(File:[^"]+)"[^>]*class="mw-file-description"[^>]*>\s*<img[^>]*src="([^"]+)"',m.group(1)):
            files.append((urllib.parse.unquote(f),('https:'+src) if src.startswith('//') else src))
    return subs, files
if __name__=='__main__':
    for n in sys.argv[1:]:
        s,f=cat(n); print('##',n,'| subs:',s,'| files:',len(f)); time.sleep(2)
