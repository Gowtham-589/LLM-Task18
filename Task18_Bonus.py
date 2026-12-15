import sys,subprocess as sp,time,threading,tkinter as tk,json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
print("Task 18 Bonus | Loading analyzer...", flush=True)
import Task18 as app
from fastapi.testclient import TestClient
# Windows recorder. Run alongside Task18.py.
# On a different machine install imageio-ffmpeg alongside the Task18 dependencies.
from importlib.metadata import distribution, PackageNotFoundError
from shutil import which

ff = which("ffmpeg")
if not ff:
    try:
        package = distribution("imageio-ffmpeg")
        ff = next((str(package.locate_file(f)) for f in package.files or []
                   if f.name.startswith("ffmpeg") and f.suffix == ".exe"
                   and package.locate_file(f).is_file()), None)
    except PackageNotFoundError:
        pass
if not ff:
    raise SystemExit(f'Install the recorder with: "{sys.executable}" -m pip install imageio-ffmpeg')
output = ROOT / ("Task18_Bonus_" + time.strftime("%Y%m%d_%H%M%S") + ".mp4")
if "--check" in sys.argv:
    print("Recorder ready", app.PROVIDER, ff)
    raise SystemExit(0)
w=tk.Tk()
w.title('Task18.py | Resume Analyzer Demo')
w.geometry('1056x594+35+30')
bg='#0b1627'; mint='#64e5c0'; white='#f4f7ff'; gray='#adc0d6'
c=tk.Canvas(w,width=1056,height=594,bg=bg,highlightthickness=0)
c.pack()
def label(x,y,t,size=15,col=white,b=False,font='Segoe UI'):
    return c.create_text(x,y,text=t,fill=col,anchor='nw',font=(font,size,'bold' if b else 'normal'))
def page(i,title,sub):
    c.delete('all')
    label(42,24,'TASK 18    /    RESUME ANALYZER',12,mint,True)
    label(846,24,'LOCAL   /   0%d OF 04'%i,12,gray,True)
    label(40,65,title,29,white,True)
    label(43,125,sub,15,gray)
    c.create_rectangle(42,174,1014,511,fill='#142640',outline='')
    for k in range(4):
        c.create_rectangle(43+245*k,556,280+245*k,560,fill=mint if k<i else '#28405d',outline='')
    w.update()
def line(y,t,color=white):label(70,y,t,16,color,False,'Consolas')
def hold(seconds):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        w.update();time.sleep(.04)
sample=app.ROOT/'sample.txt'
data=sample.read_text(encoding='utf-8-sig').encode() if sample.exists() else app.SAMPLE.encode()
if data.decode('utf-8-sig').strip()!=app.SAMPLE:
    raise SystemExit('Use the original fictional sample.txt for this demo.')
page(1,'Upload a sample resume','Data analyst   /   Required skills: Python, SQL and Tableau')
line(202,'sample.txt                                    UTF-8  /  TXT',mint)
line(258,app.SAMPLE)
btn=c.create_rectangle(70,409,384,468,fill=mint,outline='')
caption=label(94,422,'Upload & analyze   →',16,bg,True)
hold(.6)
print('Recording. Keep the demo window open until the video is saved.', flush=True)
log=open(output.with_suffix('.log'),'w')
p=sp.Popen([ff,'-y','-loglevel','error','-f','gdigrab','-draw_mouse','0','-framerate','10','-i','title='+w.title(),'-vf','crop=1056:594:0:0,scale=1280:720','-c:v','libx264','-preset','ultrafast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(output)],stdin=sp.PIPE,stderr=log,creationflags=sp.CREATE_NO_WINDOW)
try:
    hold(4)
    assert p.poll() is None,'Capture failed. Check the recording log.'
    with TestClient(app.app) as client:
        def upload(content):
            return client.post('/analyze',data={'job_description':app.JOB},files={'file':('sample.txt',content,'text/plain')})
        results=[]
        def send():results.append(upload(data))
        threading.Thread(target=send,daemon=True).start()
        start=time.monotonic()
        while not results and time.monotonic()-start<190:
            c.itemconfigure(caption,text='Analyzing   /   %d s'%int(time.monotonic()-start));hold(.2)
        if not results:
            raise SystemExit('The analyzer timed out.')
        r=results[0];d=r.json();print(r.status_code,d,flush=True)
        if r.status_code!=200 or d.get('score')!=67:
            raise SystemExit(f'Unexpected resume response: {d}')
        page(2,'Read the structured response',f"POST /analyze    •    HTTP {r.status_code}    •    {d['model']}")
        line(198,'{',mint)
        fields=['candidate_name','skills','matched_skills','missing_skills','score']
        for i,key in enumerate(fields):
            line(237+i*40,'  "'+key+'": '+json.dumps(d[key])+(',' if i<4 else ''))
        line(440,'}',mint)
        hold(6)
        page(3,'How the score is calculated','Each required skill counts once. Extra skills do not change the score.')
        label(72,200,str(d['score'])+'/100',48,mint,True)
        line(306,'Matched     '+', '.join(d['matched_skills']),mint)
        line(352,'Missing     '+', '.join(d['missing_skills']),'#ffca88')
        label(72,421,d['reasoning'],15)
        hold(7)
        e=upload(b'');print(e.status_code,e.json(),flush=True)
        assert e.status_code==422
        page(4,'Try an empty file','The API rejects the upload before scoring.')
        line(213,'POST /analyze     sample.txt     0 bytes')
        line(273,'HTTP '+str(e.status_code),'#ffca88')
        line(325,json.dumps(e.json()))
        label(70,413,'Both checks passed. A human reviewer must verify the evidence.',16,mint,True)
        hold(6)
except (tk.TclError, KeyboardInterrupt):
    raise SystemExit("Recording stopped.") from None
finally:
    if p.poll() is None:
        try:
            p.communicate(b'q', timeout=60)
        except sp.TimeoutExpired:
            p.kill()
            p.wait()
    log.close()
    try:
        w.destroy()
    except tk.TclError:
        pass
if p.returncode or not output.exists() or not output.stat().st_size:
    raise SystemExit(f"Recording failed. See {log.name}")
print("PASS | HTTP 200 and expected HTTP 422 verified.")
print("Saved", output)
