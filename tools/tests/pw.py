import os,mimetypes
from playwright.sync_api import sync_playwright
ROOT='/home/claude/v2'
def serve(pg):
    def h(r):
        u=r.request.url.split('://g.test/',1)[1].split('?')[0].split('#')[0] or 'index.html';p=os.path.join(ROOT,u)
        if os.path.exists(p):r.fulfill(body=open(p,'rb').read(),content_type=mimetypes.guess_type(p)[0] or 'application/octet-stream')
        else:r.fulfill(status=404,body='')
    pg.route('http://g.test/**',h)
    pg.route('**/fonts.g*/**',lambda r:r.abort())
def launch(p):return p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--disable-background-networking'])
