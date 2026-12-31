import http from 'node:http';import path from 'node:path';import fs from 'node:fs';
const root=path.resolve(process.argv[2]);const mime={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.mp4':'video/mp4','.png':'image/png','.jpg':'image/jpeg','.gif':'image/gif','.svg':'image/svg+xml'};
http.createServer((req,res)=>{let p=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));if(!p.startsWith(root+path.sep)){res.writeHead(403).end();return}
try{let st=fs.statSync(p);let type=mime[path.extname(p)]||'application/octet-stream';let size=st.size;let range=req.headers.range;let head={'Content-Type':type,'Accept-Ranges':'bytes','Cache-Control':'no-store'};
if(range){let m=range.match(/^bytes=(\d+)-(\d*)$/);if(!m){res.writeHead(416).end();return}let start=+m[1],end=m[2]?Math.min(+m[2],size-1):size-1;res.writeHead(206,{...head,'Content-Range':`bytes ${start}-${end}/${size}`,'Content-Length':end-start+1});fs.createReadStream(p,{start,end}).pipe(res)}
else {res.writeHead(200,{...head,'Content-Length':size});fs.createReadStream(p).pipe(res)}}catch{res.writeHead(404).end()}}).listen(9176,'127.0.0.1')
