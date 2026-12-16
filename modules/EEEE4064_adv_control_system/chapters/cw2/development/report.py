from pathlib import Path
from scipy.io import loadmat
import numpy as np
import os, base64, re
from html import escape
os.chdir(Path(__file__).resolve().parent)
a=loadmat('release/runs.mat')
t=a['t'].ravel()*1000
w=a['w'].ravel()
runs=a['S'].ravel()
colors=['#176496','#b64d10','#008363','#853c9b','#374459']
names=['Full feedback','Full forward','Reduced feedback','Reduced forward','Digital feedback']
def plot(title,x,ys,xt,yt,band=False,log=False,ids=range(5),samples=None):
    def X(v):
        fn=np.log10 if log else lambda z:z
        return 60+775*(fn(v)-fn(xt[0]))/(fn(xt[-1])-fn(xt[0]))
    def Y(v): return 218-194*(v-yt[0])/(yt[-1]-yt[0])
    s=f'<figure><b>{title}</b><svg viewBox="0 0 870 258" role="img" aria-label="{title}">'
    if band:
        s+=f'<rect x="60" width="775" y="{Y(10.2)}" height="{Y(9.8)-Y(10.2)}" fill="#daf3e8"/><path stroke="#a34c28" stroke-dasharray="5 4" d="M{X(45)} 24V218"/>'
    for v in yt:
        s+=f'<path stroke="#d7e0e7" d="M60 {Y(v)}H835"/><text x="48" y="{Y(v)+5}" text-anchor="end">{v}</text>'
    for v in xt:s+=f'<text x="{X(v)}" y="244" text-anchor="middle">{v}</text>'
    ix=np.where((x>=xt[0])&(x<=xt[-1]))[0]
    for j in ids:
        ii=ix[::max(1,len(ix)//1100)]
        if j==4 and "voltage" in title:ii=ix
        ii=ii[(ys[j][ii]>=yt[0])&(ys[j][ii]<=yt[-1])]
        yy=ys[j][ii]
        pts=' '.join(f'{u:.2f},{v:.2f}' for u,v in zip(X(x[ii]),Y(yy)))
        dash='stroke-dasharray="6 5"' if j==4 else ''
        s+=f'<polyline class="l{j}" points="{pts}" {dash} stroke="{colors[j]}" stroke-width="2.3" fill="none"/>'
        if samples is not None:
            for k in ix[ix%100==0]:
                s+=f'<circle class="l{j}" cx="{X(x[k]):.2f}" cy="{Y(samples[j][k]):.2f}" r="3.3" stroke="{colors[j]}" fill="white" stroke-width="1.6"/>'
    return s+'</svg></figure>'
def table(head,body):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in body)+'</tbody></table></div>'
def letter(j):return f'<strong style="color:{colors[j]}">{"ABCDE"[j]}</strong>'
def trials(header,data):
    return table(header,[[f'{v:.2f}' for v in row] for row in data])
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CW2 · HDD seek | HDD_Control.m walkthrough</title>
<style>
*{box-sizing:border-box}body{background:#f3f6f7;color:#162e3b;margin:0;font:16px/1.58 system-ui,sans-serif}main{max-width:1000px;margin:auto;padding:30px 20px 70px}
nav,footer{display:flex;gap:15px;flex-wrap:wrap;border-bottom:1px solid #ccd8dd;padding:14px 0;font-size:14px}nav b{margin-right:auto}
a{color:#115e79}h1,h2,h3{line-height:1.17;letter-spacing:-.03em}h1{font-size:clamp(34px,5vw,54px);margin:18px 0}h2{font-size:28px;margin:7px 0 16px}h3{font-size:20px}small{display:block;color:#126856;font-weight:700;letter-spacing:.11em;margin-top:42px}
p,li{max-width:82ch}figure,.scroll,aside{background:white;border:1px solid #d6dee3;border-radius:10px;margin:15px 0;overflow:auto}figure,aside{padding:18px}aside{border-left:5px solid #008363;background:#ebf7f1}table{width:100%;font-variant-numeric:tabular-nums;border-collapse:collapse;white-space:nowrap;text-align:right}td,th{padding:10px 14px;border-bottom:1px solid #e1e7e9}th{color:#455966;font-size:14px}td:first-child,th:first-child{text-align:left}tr:last-child td{border:0}
svg{width:100%;min-width:560px;display:block}text{font:15px system-ui;fill:#475e6d}button{cursor:pointer;background:white;border:1px solid #ccd8dd;border-radius:6px;padding:8px 11px;font:inherit;font-size:14px;margin:2px}button[aria-pressed=false]{opacity:.45;text-decoration:line-through}
code{font-size:.95em;color:#12485b}summary{cursor:pointer;color:#135c78;font-weight:650}img{width:100%}details{margin:14px 0}
@media print{body{background:white;font-size:12px}figure,.scroll,aside{break-inside:avoid}svg{min-width:0}nav,button{display:none}td,th{font-size:11px;padding:5px}}

:root{scroll-padding-top:124px;overflow-anchor:none}
#tools{position:sticky;top:0;background:#f3f6f7;z-index:3;border-bottom:1px solid #b7cbd3;padding:9px 0;box-shadow:0 6px 7px -8px #224658}
.row{display:flex;align-items:center;gap:5px;flex-wrap:wrap}
#tools button{margin:0;padding:6px 10px;font-size:14px}
#tools button:hover,summary:hover{background:#e3eff1}
select{flex:1;min-width:0;padding:7px;border:1px solid #c4d4db;border-radius:6px;color:#153c4d;font:inherit;font-size:14px;background:white}
#filters{margin-top:7px}#filters button[aria-pressed=true]{border-bottom:3px solid var(--ink)}
#filters button:last-child{margin-left:auto}
section{margin:36px 0;border-top:1px solid #c7d6dc}
section small{margin-top:19px;margin-bottom:10px}
pre{white-space:pre;overflow:auto;font:14px/1.65 Consolas,monospace;background:#142e3c;color:#ecf6fb;padding:16px;border-radius:8px}
pre span{color:#91acbb;user-select:none}pre i{font-style:normal;color:#9ee4c8}
summary{padding:8px 0;font-size:15px}
code{background:#e2ecf0;padding:1px 4px;border-radius:3px;overflow-wrap:anywhere}
.kicker{font-size:14px;color:#456372}#run{margin-top:20px}
#filters button[aria-pressed=false]{opacity:.65}
#tools label{font-size:13px;font-weight:650}
@media(max-width:850px){#filters span,#tools label{display:none}#filters button{flex:1}main{padding:12px}#filters{flex-wrap:nowrap}#tools button{padding:6px 7px}h2{font-size:24px}}
@media print{#tools,.source{display:none}section{margin:10px 0}tr[hidden]{display:table-row}svg [hidden]{display:inline}}
</style><main>
<nav><b>EEEE4064 &nbsp; / &nbsp; CW2</b><a href="#s01">Start at 01</a><a href="#s08">Results</a><a href="#s11">Figures</a><a href="guide.html">Concept guide ↗</a></nav>
<small id="run">HDD_CONTROL.M &nbsp; / &nbsp; SCRIPT WALKTHROUGH</small>
<h1>Five ways to move 10 mm</h1>
<p>All five controllers pass. <b>C settles fastest at 26.06 ms.</b> B uses the least voltage at 3.99 V. Follow the script in order to see how these figures were measured.</p>
"""
# Derive headings, line ranges and expandable listings from the current script.
lines=Path('../HDD_Control.m').read_text(encoding='utf-8-sig').splitlines()
starts=[i for i,l in enumerate(lines) if re.match(r'^%% (?:[0-9]{2} |Local functions)|^function ',l)]
blocks={}
for start,stop in zip(starts,starts[1:]+[len(lines)]):
    first=lines[start]
    if first.startswith('%% Local'):continue
    if first.startswith('%%'):
        key,title=first[3:].split(None,1)
    else:
        key=title=first.split('(')[0].split()[-1]
    while not lines[stop-1].strip():stop-=1
    blocks[key]=(title,start,stop)

def listing(key):
    title,start,stop=blocks[key]
    code=[]
    for i in range(start,stop):
        line=escape(lines[i])
        if line.lstrip().startswith('%'):line=f'<i>{line}</i>'
        code.append(f'<span>{i+1:3}   </span>'+line)
    label='Show MATLAB code' if key.isdigit() else key+'() · inputs, outputs and code'
    return f'<details class="source"><summary>{label} &nbsp; · &nbsp; lines {start+1}–{stop}</summary><pre>'+chr(10).join(code)+'</pre></details>'

def section(n,body):
    key=f'{n:02}'
    title,start,stop=blocks[key]
    return f'<section id="s{key}"><small>%% {key} &nbsp; / &nbsp; LINES {start+1}–{stop}</small><h2>{title}</h2>'+body+listing(key)+'</section>'

html+='''<div id="tools"><div class="row"><label for="jump">HDD_Control.m</label>
<select id="jump" aria-label="Jump to script section"><option value="run">Overview · default run</option>'''
for key,(title,_,_) in blocks.items():
    if key.isdigit():html+=f'<option value="s{key}">{key} · {escape(title)}</option>'
html+='''<option value="helpers">Local functions</option></select>
<button id="prev" aria-label="Previous section">←</button><button id="next" aria-label="Next section">→</button></div>
<div class="row" id="filters" role="group" aria-label="Visible designs">'''
for j in range(5):
    html+=f'<button style="--ink:{colors[j]}" aria-pressed="true" aria-label="{"ABCDE"[j]} {names[j]}">{letter(j)}<span> {names[j]}</span></button>'
html+='''<button id="all">All</button></div></div>
<p class="kicker">Toggle A–E to filter comparison tables and plots. Use All to reset. The conclusions and tuning trials describe the complete default run.</p>'''
def compare(head,body):
    markup=table(head,body)
    for j in range(5):
        markup=markup.replace('<tr><td>',f'<tr class="l{j}"><td>',1)
    return markup
rows=[]
for j,(ts,os,v,cmd) in enumerate(a['sl']):
    rows.append([letter(j)+' · '+names[j],f'{ts:.2f}',f'{os:.2f}',f'{v:.2f}',f"{a['BW'][j,0]:.1f}",'Pass' if ts<=45 and os<=4 and v<=12 else 'Fail'])
html+=compare('Simulink|Settle (ms)|OS (%)|Peak (V)|BW (rad/s)|Result',rows)

html+="""
<h3>Run alongside this page</h3>
<p>Open <a href="HDD_Control.m">HDD_Control.m</a> in MATLAB with <a href="HDD_Seek.slx">HDD_Seek.slx</a> in the current folder. The script uses Control System Toolbox and Simulink. Run once from the top, or use <b>Run Section</b> in order starting at 01. Section 01 clears variables and closes figures.</p>
<p>Use the arrows above to follow the numbered sections. Expand the code under each explanation to match lines in the editor. If you change a parameter, rerun from that section through 13. This page shows the saved R2026b run of the model exported for R2025a.</p>
<aside><b>Follow C through the script.</b> Its index is always <code>j = 3</code>. Build <code>design(3)</code> → simulate <code>M{3}</code> → read <code>S{3}</code> → compare <code>results(3,:)</code>. <button data-pick="2">Show C only</button></aside>
"""
html+=section(1,"""
<p>Read the limits in SI units first. Section 08 converts the deadline to milliseconds before testing it against the measured settling time.</p>
"""+table("Variable|Default|What to check",[
['seek','0.010 m','10 mm from rest'],['tol','0.02','9.8–10.2 mm band'],
['TsMax','0.045 s','Stay in band by 45 ms'],['OSmax','4%','Peak ≤ 10.4 mm'],
['Vlim','12 V','Applied voltage within ±12 V']])+"""
<p><code>dt</code> is the 20 μs simulation step. <code>t</code> contains 6,001 samples from 0 to 120 ms. E updates its controller every 25 steps.</p>""")
html+=section(2,"""
<p>Read the columns of <code>A</code> and <code>K</code> in the same order throughout the script.</p>
<pre>x = [motor position, head position, motor speed, head speed]ᵀ
C = [0               1              0            0]</pre>
<p><code>P = ss(A, B, C, 0)</code> maps motor voltage to head position. Both rank checks must return 4. Passing them allows regulator and observer pole placement with this actuator and sensor.</p>""")
html+=section(3,"""
<p>The overshoot and settling limits give starting estimates of ζ ≥ 0.716 and σ ≥ 86.9 s⁻¹. The 14% decay margin and rounding give <code>sigma = 100</code>. The selected damping gives <code>wd = 70</code> rad/s.</p>
"""+table('Variable|Poles (s⁻¹)|Role',[
['seekPair','−100 ± 70j','Main seek motion'],['flexPair','−110 ± 695j','Near the flexible mode'],
['qFull','−300, −440, −550, −650','Full observer'],['qRed','−500, −700, −900','Reduced observer']])+"""
<p><code>p</code> contains both regulator pairs. Their decay rates are close, so check the full response in <a href="#s12">12</a> before accepting the design.</p>""")
html+=section(4,"""
<p><code>makeController</code> computes the gains. <code>pathType(j)</code> tells <code>integrateSeek</code> where the reference enters. C and D share the same compensator, but C uses <code>"feedback"</code> and D uses <code>"forward"</code>.</p>
"""+table('Index j|Observer|pathType(j)|Controller input|Demand',[
[letter(j)+f' · {j}', ['Full','Full','Reduced','Reduced','Reduced, 0.5 ms'][j],
'"forward"' if j in [1,3] else '"feedback"','y − r' if j in [1,3] else 'y','−v' if j in [1,3] else 'Nr − v'] for j in range(5)])+"""
<p>For C, <code>makeController(P, p, qRed, "reduced")</code> estimates motor position and both velocities. The measured head position enters directly through <code>d.D</code>. The state z = b̂ − Ly avoids differentiating the sensor signal.</p>
<p><b>Check the printed gains.</b> Continuous K ≈ [−42.50, 288.412, −4.958, −0.241]. The full gain L has four rows and the reduced gain has three. Both state feedback gains K have four columns.</p>
<p>For E, <code>c2d</code> constructs <code>Pd</code> with a zero-order hold. The script maps the poles with exp(pT) and recomputes K and L. The physical plant in Simulink remains continuous.</p>
<a href="#makeController">Inspect makeController</a>""")
html+=section(5,"""
<p><code>integrateSeek</code> starts each run at rest and limits the applied voltage. It uses RK4 for A–D. For E it holds each voltage for 25 steps while the head continues to move.</p>
<pre>M{3}          6001 × 3    C’s complete MATLAB trace
M{3}(:,1)     6001 × 1    head position (m)
M{3}(:,2)     6001 × 1    applied voltage (V)
M{3}(:,3)     6001 × 1    requested voltage (V)</pre>
<p><a href="#measure">measure</a> reduces this trace to <code>mat(3,:)</code>. Expect roughly <b>[26.06, 1.7724, 6.2443, 6.2443]</b> for settling time in ms, overshoot in %, peak applied voltage and peak demand. The last two match because C never clips.</p>""")
html+=section(6,"""
<p><code>sim('HDD_Seek')</code> runs all five subsystems. For C, <code>result.get('run3')</code> becomes <code>S{3}</code>. The same measurement function writes <code>sl(3,:)</code>.</p>
"""+"""<details><summary>Follow a signal through the Simulink model</summary>
<p>The target drives five independent plants. Inside each subsystem, the compensator has state matrices F, G, H, D from <code>design(j)</code>. The three logging lines join the vertical Mux at the right. Only the head measurement returns to the controller.</p>
<h3>A, C and E · Feedback</h3><p>v = G꜀ y &nbsp; · &nbsp; u = sat(Nr − v). The plant has an integrator, so N = dcgain(G꜀) gives unit closed-loop DC gain. E updates v at 2 kHz and holds it between samples.</p>
<img src="development/feedback.png" alt="C Simulink feedback subsystem">
<h3>B and D · Forward</h3><p>v = G꜀(y − r) &nbsp; · &nbsp; u = sat(−v). The command enters the compensator. Its feedthrough now determines the initial voltage.</p>
<img src="development/forward.png" alt="B Simulink forward subsystem"></details>

<p><code>delta</code> contains the largest absolute MATLAB–Simulink difference in each trace column. Check the time grid first if your values differ.</p>
"""+compare('Design|Head (m)|Applied (V)|Demand (V)',[[letter(j)]+[f'{v:.3g}' for v in row] for j,row in enumerate(a['delta'])])+"""
<p>E has the largest difference. MATLAB propagates the held input exactly while Simulink uses ode4. The difference is too small to change the reported seek metrics.</p>""")
html+=section(7,"""
<p>Now use the linear model with the limiter inactive. <code>plant</code> is P for A–D and Pd for E. The two checks verify stability and unit DC tracking.</p>
"""+table('Channel|Input → output|Saved variables',[
['T','Target → head','BW, mag, phaseDeg'],['Un','Sensor noise → drive voltage','noise, noise3k']])+"""
<p><code>BW</code> is the first 3 dB drop from DC. <code>noise3k</code> is the voltage amplitude in mV for 1 μm of sensor noise at 3,000 rad/s. It describes one sinusoid. Total noise power depends on the sensor spectrum.</p>
<p>These arrays feed the tables in 08 and the <a href="#s13">frequency plots in 13</a>.</p>""")
def paired(j,col):
    return [f"{a[k][j,col]:.4f}" for k in ('mat','sl')]
html+=section(8,"""
<p>Read the three Command Window tables together. M means MATLAB and SL means Simulink. <code>pass</code> uses Simulink settling time, overshoot and peak applied voltage.</p>
<h3>Seek comparison</h3>"""+compare('Design|M_ms|SL_ms|M_OSpct|SL_OSpct|Pass',
[[letter(j)]+paired(j,0)+paired(j,1)+[rows[j][-1]] for j in range(5)])+"""
<h3>Peak absolute voltage</h3>"""+compare('Design|M_V|SL_V|M_Demand_V|SL_Demand_V',
[[letter(j)]+paired(j,2)+paired(j,3) for j in range(5)])+"""
<h3>Bandwidth and noise gain</h3>"""+compare('Design|BW_rad_s|Noise_mV_um',
[[letter(j),f"{a['BW'][j,0]:.2f}",f"{a['noise3k'][j,0]:.5f}"] for j in range(5)])+"""
<aside><code>times(~pass) = Inf</code> excludes failing runs from the minimum. All five pass, so <code>fastest = 3</code>. C retains 5.76 V of headroom. B saves 2.26 V at the cost of 10.72 ms.</aside>""")

html+=section(9,"""<p>Hold D’s forward path and K fixed. Set the observer poles to <code>−decay × [1, 1.4, 1.8]</code>. At rest the initial request is <code>d.D * seek</code>, so its sign can change with the gain.</p>"""+
trials('Decay (s⁻¹)|Initial (V)|Settle (ms)|OS (%)|Applied peak (V)|Demand peak (V)',a['sensitivity'])+
"""<p>Read row 3 of <code>sensitivity</code>. The initial demand is −18.52 V and the motor pushes the wrong way at −12 V. With the default decay of 500 s⁻¹ the initial request is only +0.46 V. A reduced observer can produce a spike, depending on tuning and the reference path.</p>""")
html+=section(10,"""<p>Each row of <code>sampled</code> repeats E’s seek with gains recomputed for a different sample period. The plant still advances every 20 μs.</p>"""+
trials('Period (ms)|Settle (ms)|OS (%)|Applied peak (V)|Demand peak (V)',a['sampled'])+
"""<p>Row 2 reproduces E. It costs 0.06 ms relative to C. At 2 ms sampling the penalty grows to 1.04 ms. These runs assume no computation delay, quantisation or parameter uncertainty.</p>""")
matRuns=a['M'].ravel()
html+=section(11,"""<button data-pick="0,1">A vs B</button> <button data-pick="2,3">C vs D</button> <button data-pick="2,4">C vs E</button>
<p>Figure 1 in MATLAB gives each design a row. Here the same traces share axes. Lines show MATLAB and circles mark every 100th Simulink sample. E is dashed. Isolate a design to check the agreement.</p>"""+
plot('Head position (mm) · time (ms)',t,[r[:,0]*1000 for r in matRuns],[0,10,20,30,40,45,50,60,75],[0,2,4,6,8,10,11],True,samples=[r[:,0]*1000 for r in runs])+
plot('Applied voltage (V) · time (ms)',t,[r[:,1] for r in matRuns],[0,5,10,15,20,25,30,35,40],[-12,-8,-4,0,4,8,12],samples=[r[:,1] for r in runs])+
"""<p>Routing the command through the compensator adds 5.16 ms for the full observer and 5.92 ms for the reduced observer. B and D both reduce peak voltage and overshoot. None of the default runs clips.</p>""")
html+=section(12,"""<p>In Figure 2 read from right to left. The green band spans 9.8–10.2 mm and the vertical line marks 45 ms. The upper edge of the plot is the 10.4 mm overshoot limit.</p>"""+
plot('Settling detail (mm) · time (ms)',t,[r[:,0]*1000 for r in runs],[20,25,30,35,40,45,50,55,60],[9.4,9.6,9.8,10,10.2,10.4],True)+
"""<p><code>measure</code> checks all 6,001 samples through 120 ms. For C the last point outside is at 26.04 ms. The next sample gives 26.06 ms. A and C use different observer poles, so their difference cannot be attributed to observer order alone.</p>""")
curves="""<p>Figure 3 uses the arrays from 07. For E these are responses at sampling instants, below the Nyquist frequency of 6,283 rad/s.</p>"""
curves+=plot('Head / target (dB) · angular frequency (rad/s)',w,a['mag'],[1,10,100,500,1000,4000],[-105,-80,-60,-40,-20,-3,5],log=True)
curves+=plot('Tracking phase (degrees) · angular frequency (rad/s)',w,a['phaseDeg'],[1,10,100,500,1000,4000],[-480,-360,-240,-120,0],log=True)
curves+='<p>C tracks up to 125.5 rad/s at the −3 dB criterion, compared with 92.7 for B. Near 647 rad/s, C has a local peak of −12.85 dB. It still attenuates motion there. A and B share poles but their different tracking zeros give different bandwidths.</p>'
curves+=plot('Drive / sensor noise (mV per μm) · angular frequency (rad/s)',w,a['noise'],[1,10,100,500,1000,4000],[0,.2,.4,.6,.8],log=True)

html+=section(13,curves+"""
<p>A and B share the same noise curve, as do C and D. At 3,000 rad/s a 1 μm sinusoid produces 0.107 mV in A/B, 0.127 mV in C/D and 0.169 mV in E. Compare C and E to see the noise trade-off despite their similar seek times.</p>
<aside><b>Selection.</b> Choose C for the fastest nominal seek. Choose B for lower voltage and overshoot. E is the sampled alternative if the drive can tolerate its higher gain at 3,000 rad/s.</aside>""")
html+='<section id="helpers"><small>HDD_CONTROL.M</small><h2>Local functions</h2>'
for key,used in [('makeController','04, 09, 10'),('integrateSeek','05, 09, 10'),('measure','05, 06, 09, 10'),('plotResponses','13')]:
    html+=f'<div id="{key}">Used in '+', '.join(f'<a href="#s{i}">{i}</a>' for i in used.split(', '))+listing(key)+'</div>'
html+="""</section>
<footer><a href="Coursework%202%20Guidelines.pdf">Brief</a><a href="EEEE4064%20Coursework%202%20Marking%20Rubric.pdf">Rubric</a><a href="guide.html#frequency">Frequency concepts</a><a href="#">Back to results ↑</a></footer>
</main><script>

const buttons=[...document.querySelectorAll('#filters [aria-pressed]')]
function show(ids){
 const anchor=targets[jump.selectedIndex]
 const before=anchor.getBoundingClientRect().top
 buttons.forEach((b,i)=>{
   const visible=ids.includes(i)
   b.setAttribute('aria-pressed',String(visible))
   document.querySelectorAll('.l'+i).forEach(e=>e.style.display=visible?'':'none')
 })
 window.scrollBy(0,anchor.getBoundingClientRect().top-before)
}
buttons.forEach((b,i)=>b.onclick=()=>{
 const ids=buttons.flatMap((el,j)=>el.getAttribute('aria-pressed')==='true'?[j]:[])
 const next=ids.includes(i)?ids.filter(j=>j!==i):ids.concat(i)
 show(next.length?next:[0,1,2,3,4])
})
document.querySelector('#all').onclick=()=>show([0,1,2,3,4])
document.querySelectorAll('[data-pick]').forEach(b=>b.onclick=()=>show(b.dataset.pick.split(',').map(Number)))
const jump=document.querySelector('#jump')
const targets=[...jump.options].map(o=>document.getElementById(o.value))
function sync(){
 let index=0
 targets.forEach((el,i)=>{if(el.getBoundingClientRect().top<155)index=i})
 if(window.innerHeight+scrollY>=document.documentElement.scrollHeight-2)index=targets.length-1
 jump.selectedIndex=index
 document.querySelector('#prev').disabled=index===0
 document.querySelector('#next').disabled=index===targets.length-1
}
function go(i){ location.hash=targets[i].id; targets[i].scrollIntoView(); sync() }
jump.onchange=()=>go(jump.selectedIndex)
document.querySelector('#prev').onclick=()=>go(jump.selectedIndex-1)
document.querySelector('#next').onclick=()=>go(jump.selectedIndex+1)
window.addEventListener('scroll',sync,{passive:true})
window.addEventListener('load',sync)
sync()
</script></html>"""
for n in ['feedback','forward']:
    html=html.replace('development/'+n+'.png','data:image/png;base64,'+base64.b64encode(Path('release/'+n+'.png').read_bytes()).decode())
Path('../execution.html').write_text(html,encoding='utf-8')

