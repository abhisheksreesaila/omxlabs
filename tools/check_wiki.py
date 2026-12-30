#!/usr/bin/env python3
"""Every wiki page in the browser, dark and light, at 1440, 1080 and 390: no errors, no sideways scroll, no dead link, one row lit in the sidebar, the header's
parts side by side; and the header, sidebar and footer styled exactly as on the wiki's quick start (a page's own stylesheet must not reach them).

    pixi run python tools/check_wiki.py [0/2]     # from an env with playwright, as check_site.py; 0/2 and 1/2 are two halves to run side by side
"""
import sys,os,threading,functools,http.server,socketserver,urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"build"/"wiki-shots"; OUT.mkdir(parents=True,exist_ok=True)
part,parts=(int(n) for n in (sys.argv[1] if len(sys.argv)>1 else "0/1").split("/"))
failed=0
sys.dont_write_bytecode=True
import wiki
pages=[]
for prod,(c,groups) in wiki.WIKIS.items():
    for _,items in groups:
        for l,t,x in items:
            if t.startswith(("http","/")): continue
            pages+= [f"{prod}/{t}"]+[f"{prod}/{u}" for u in x.get("under",[])]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=socketserver.ThreadingTCPServer(("127.0.0.1",0),functools.partial(Q,directory=str(ROOT))); srv.daemon_threads=True
threading.Thread(target=srv.serve_forever,daemon=True).start(); base=f"http://127.0.0.1:{srv.server_address[1]}/"
JS="""()=>{document.querySelectorAll('.menu')[3].open=true;const o={};const P=['display','fontSize','fontWeight','fontFamily','lineHeight','letterSpacing','color','backgroundColor','margin','padding','borderTopWidth','borderTopColor','borderRadius','width','height','content','boxShadow','textTransform','textDecorationLine'];
for(const sel of ['header.site','.site .in','.brand','.menu>summary','.menu .drop','.menu .drop a','.menu .drop b','.menu .drop small','.site .plain','.theme-btn','.site .cta','.wiki-shell','.wiki-toc','.wiki-toc>summary','.wiki-nav','.wiki-nav p','.wiki-nav a.up','.wiki-nav a.on','.wiki-nav a:not(.on):not(.up)','footer[data-v4-footer]','footer .wrap','footer b','footer a','footer .legal'])for(const ps of ['','::before','::after']){const e=[...document.querySelectorAll(sel)].pop();if(!e)continue;const c=getComputedStyle(e,ps||null);for(const p of P){if(['.wiki-nav','.wiki-shell','.wiki-toc'].includes(sel)&&p=='height')continue; if(ps&&c.content=='none'&&p!='content')continue;o[sel+ps+' '+p]=c[p]}}return o}"""
exe=next(str(c) for c in sorted(Path.home().glob(".cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell"),reverse=True))
refs={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=exe)
    for pg_path in pages[part::parts]:
        for w,scheme in ((1440,"dark"),(1440,"light"),(1080,"dark"),(390,"dark")):
            ctx=b.new_context(viewport={"width":w,"height":900},color_scheme=scheme); pg=ctx.new_page(); errs=[]; bad=[]
            pg.on("console",lambda m:m.type=="error" and errs.append(m.text[:150])); pg.on("pageerror",lambda e:errs.append(str(e)[:150]))
            pg.on("response",lambda r:r.url.startswith(base) and r.status>=400 and bad.append(r.url[len(base)-1:]))
            pg.goto(base+pg_path,wait_until="load"); pg.wait_for_timeout(500)
            r=pg.evaluate("""()=>{const o=document.documentElement.scrollWidth-innerWidth; const side=document.querySelector('.wiki-toc'),d=document.querySelector('.wiki-detail');
              const dr=d.getBoundingClientRect(); const wide=[...d.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect(); if(r.width<2||r.right<=innerWidth+1) return false; for(let q=e.parentElement;q&&q!==document.body;q=q.parentElement){if(getComputedStyle(q).overflowX!=='visible') return false} return true}).slice(0,3).map(e=>e.tagName+'.'+e.className);
              const hp=[...document.querySelectorAll('.site .brand,.site .menu>summary,.site .plain,.site .theme-btn,.site .cta')].map(e=>e.getBoundingClientRect()).filter(r=>r.width); let lap=0; hp.forEach((r,i)=>{if(i&&r.left<hp[i-1].right-1)lap++; if(r.right>innerWidth)lap++}); return {lap,parts:hp.length,o,bg:getComputedStyle(document.body).backgroundColor,dl:Math.round(dr.left),dt:Math.round(dr.top),on:document.querySelectorAll('.wiki-nav a.on').length,open:side.open,wide,h:document.querySelectorAll('h1').length,links:[...document.querySelectorAll('a[href]')].map(a=>a.href)}}""")
            msg=[]
            if r["o"]>0 or r["wide"]: msg.append(f"overflow {r['o']} {r['wide']}")
            if r["on"]!=1: msg.append(f"on={r['on']}")
            if r["lap"] or r["parts"]!=(6 if w<761 else 8): msg.append(f"header {r['lap']} overlaps, {r['parts']} parts")
            if errs: msg.append("ERR "+"; ".join(errs[:2]))
            if bad: msg.append("404 "+",".join(bad[:4]))
            want="rgb(18, 20, 19)" if scheme=="dark" else "rgb(250, 249, 245)"
            if r["bg"]!=want: msg.append("bg "+r["bg"])
            if w==1440 and scheme=="light":
                for l in set(r["links"]):
                    if l.startswith(base):
                        f=ROOT/urllib.parse.unquote(urllib.parse.urlparse(l).path).lstrip("/")
                        if not (f.is_file() or (f/"index.html").is_file()): msg.append("dead "+l[len(base)-1:])
            if scheme=="dark" and w!=1080: pg.screenshot(path=str(OUT/f"{pg_path.replace('/','_')}-{w}.png"))
            if scheme=="dark":
                mine=pg.evaluate(JS); key=(pg_path.split("/")[0],w)
                if key not in refs:
                    q=ctx.new_page(); q.goto(base+key[0]+"/wiki/",wait_until="load"); q.wait_for_timeout(250); refs[key]=q.evaluate(JS); q.close()
                # (the list's own summary shows only on narrow windows; the lit row is as tall as its label)
                odd=[k for k,v in refs[key].items() if mine.get(k)!=v and k in mine and not k.startswith((".wiki-nav a.on",".wiki-shell",".site .cta width",".wiki-nav a:not")) and not (w>1000 and k.startswith(".wiki-toc>summary"))]
                if odd: msg.append("frame differs: "+", ".join(odd[:4]))
            failed+=bool(msg)
            print(w,scheme,pg_path,"left",r["dl"],"|"," | ".join(msg) or "ok",flush=True)
            ctx.close()
    b.close()
print("failed:",failed); sys.exit(bool(failed))
