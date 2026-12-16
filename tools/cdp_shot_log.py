import base64, json, os, subprocess, sys, time, urllib.request
import websocket

# THE SAME INSTRUMENT AS cdp_shot.py, PLUS THE BROWSER CONSOLE.
# Why: the matidx pass prints its class table to stdout, and in a web build stdout is the browser console. Without
# collecting it, a captured index frame has no legend from its own run, and a legend from another run mislabels it -
# that is exactly how "pearl/eye.gdshader 440,086 px" was produced. The console is written beside the frame, so the
# frame and its legend come from the same run by construction.
URL = sys.argv[1]; OUT = sys.argv[2]; BUDGET = int(sys.argv[3]) if len(sys.argv) > 3 else 90000
PORT = 9333
prof = subprocess.check_output(['mktemp','-d']).decode().strip()
chrome = subprocess.Popen([
    'google-chrome','--headless=new','--no-sandbox','--no-first-run','--no-default-browser-check',
    '--hide-scrollbars','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader',
    '--remote-debugging-port=%d'%PORT,'--user-data-dir=%s'%prof,'--disk-cache-dir=%s/cache'%prof,
    '--window-size=412,915','--force-device-scale-factor=2','about:blank'],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def targets():
    for _ in range(60):
        try:
            j = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % PORT, timeout=2))
            pages = [t for t in j if t.get('type') == 'page']
            if pages:
                return pages
        except Exception:
            pass
        time.sleep(0.5)
    raise SystemExit('no devtools target')


lines = []
try:
    t = targets()[0]
    ws = websocket.create_connection(t['webSocketDebuggerUrl'], timeout=30, max_size=64 * 1024 * 1024)
    n = [0]

    def send(method, **params):
        n[0] += 1
        ws.send(json.dumps({'id': n[0], 'method': method, 'params': params}))
        while True:
            m = json.loads(ws.recv())
            if m.get('method') == 'Runtime.consoleAPICalled':
                lines.append(_console(m['params']))
            if m.get('id') == n[0]:
                if 'error' in m:
                    raise SystemExit('%s: %s' % (method, m['error']))
                return m.get('result', {})

    def _console(p):
        out = []
        for a in p.get('args', []):
            if 'value' in a:
                out.append(str(a['value']))
            elif a.get('type') == 'string':
                out.append(str(a.get('value', '')))
            else:
                out.append(str(a.get('description', a.get('type', ''))))
        return ' '.join(out)

    send('Page.enable')
    send('Runtime.enable')
    send('Emulation.setDeviceMetricsOverride', width=412, height=915, deviceScaleFactor=2, mobile=False)
    send('Page.navigate', url=URL)
    print('navigated', flush=True)
    send('Emulation.setVirtualTimePolicy', policy='pauseIfNetworkFetchesPending', budget=BUDGET,
         maxVirtualTimeTaskStarvationCount=1000000)
    print('virtual clock set, budget %d ms' % BUDGET, flush=True)
    ws.settimeout(140)
    expired = False
    t0 = time.time()
    while time.time() - t0 < 140:
        try:
            m = json.loads(ws.recv())
        except Exception:
            break
        if m.get('method') == 'Runtime.consoleAPICalled':
            lines.append(_console(m['params']))
        if m.get('method') == 'Emulation.virtualTimeBudgetExpired':
            expired = True
            break
    print('budget expired:', expired, 'after %.1f s real' % (time.time() - t0), flush=True)
    r = send('Page.captureScreenshot', format='png')
    open(OUT, 'wb').write(base64.b64decode(r['data']))
    print('wrote', OUT, os.path.getsize(OUT), 'bytes', flush=True)
finally:
    with open(OUT + '.console.txt', 'w') as f:
        f.write('\n'.join(lines))
    print('wrote %s.console.txt, %d lines' % (OUT, len(lines)), flush=True)
    chrome.kill()
