"""Local reproducibility check. Uses an isolated SQLite database and two HTTP processes."""
import os,sys,subprocess,urllib.request as web,http.cookiejar,urllib.parse as url,json,time,tempfile,sqlite3,secrets
from pathlib import Path
from urllib.error import HTTPError

def check():
    py=sys.executable
    host='http://127.0.0.1:8769'
    jar=http.cookiejar.CookieJar()
    client=web.build_opener(web.HTTPCookieProcessor(jar))
    def call(path,method='GET',data=None,form=False,expected=200):
        headers={}
        payload=None
        if data is not None:
            headers['X-CSRFToken']=next(c.value for c in jar if c.name=='csrftoken')
            headers['Content-Type']='application/x-www-form-urlencoded' if form else 'application/json'
            payload=(url.urlencode(data) if form else json.dumps(data)).encode()
        start=time.perf_counter()
        try:
            r=client.open(web.Request(host+path,data=payload,headers=headers,method=method),timeout=10)
        except HTTPError as ex:
            r=ex
        body=r.read()
        print(method,path,r.status,round((time.perf_counter()-start)*1000,1),'ms')
        assert r.status==expected,(path,r.status)
        return json.loads(body) if 'json' in r.headers.get('Content-Type','') else body
    def start():
        p=subprocess.Popen([py,'-m','waitress','--listen=127.0.0.1:8769','studio.wsgi:application'])
        try:
            for i in range(60):
                if p.poll() is not None:raise RuntimeError('server not running')
                try:
                    with web.urlopen(host+'/login/',timeout=2):return p
                except OSError:time.sleep(.15)
            raise TimeoutError()
        except BaseException:
            p.terminate();p.wait();raise
    def stop(p):
        p.terminate();p.wait()
        print('Stopped PID',p.pid)
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'clean.sqlite3'
        os.environ['DATABASE_URL']='sqlite:///'+db.as_posix()
        os.environ['DJANGO_ALLOWED_HOSTS']='localhost,127.0.0.1'
        os.environ['DJANGO_DEBUG']='False'
        p=start()
        try:call('/healthz/',expected=503)
        finally:stop(p)
        for args in [['migrate','--noinput'],['seed']]:
            subprocess.run([py,'manage.py',*args],check=True)
        p=start()
        try:
            print('First server PID',p.pid)
            call('/healthz/');call('/static/tabler.min.css');call('/static/desk.js')
            password=secrets.token_urlsafe(24)
            call('/signup/')
            call('/signup/','POST',dict(username='camera',password1=password,password2=password),True)
            call('/login/','POST',dict(username='camera',password=password),True)
            print('Categories:',len(call('/api/categories/')))
            row=call('/api/bookings/','POST',dict(title='Interview',gear=1,qty=2),expected=201)
            path='/api/bookings/'+str(row['id'])+'/'
            print('Created:',row['id'],row['status'],row['free'])
            call(path,'PATCH',dict(status='done'),expected=400)
            row=call(path,'PATCH',dict(status='held'))
            assert row['free']==1
            conn=sqlite3.connect(db)
            result=conn.execute('SELECT b.id,b.status,b.qty,g.free FROM rental_booking b JOIN rental_gear g ON g.id=b.gear_id').fetchone()
            conn.close()
            print('SQL id, status, qty, free:',result)
            assert result==(row['id'],'held',2,1)
        finally:stop(p)
        p=start()
        try:
            print('Restart PID',p.pid)
            again=call(path)
            assert again==row
            print('Same record:',again['id'],again['status'],again['qty'],again['free'],'OK')
        finally:stop(p)

if __name__=='__main__':
    check()
