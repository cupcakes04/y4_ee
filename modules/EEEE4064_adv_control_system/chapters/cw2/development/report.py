from pathlib import Path
from scipy.io import loadmat
import numpy as np
import os,base64
os.chdir(Path(__file__).resolve().parent)
a=loadmat('release/runs.mat')
t=a['t'].ravel()*1000
w=a['w'].ravel()
runs=a['S'].ravel()
colors=['#176496','#b64d10','#008363','#853c9b','#374459']
names=['Full feedback','Full forward','Reduced feedback','Reduced forward','Digital feedback']
def plot(title,x,ys,xt,yt,band=False,log=False,ids=range(5)):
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
    return s+'</svg></figure>'
def table(head,body):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in body)+'</tbody></table></div>'
def letter(j):return f'<strong style="color:{colors[j]}">{"ABCDE"[j]}</strong>'
def trials(header,data):
    return table(header,[[f'{v:.2f}' for v in row] for row in data])
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CW2 · HDD seek | Execution and results</title>
<style>
*{box-sizing:border-box}body{background:#f3f6f7;color:#162e3b;margin:0;font:16px/1.58 system-ui,sans-serif}main{max-width:1000px;margin:auto;padding:30px 20px 70px}
nav,footer{display:flex;gap:15px;flex-wrap:wrap;border-bottom:1px solid #ccd8dd;padding:14px 0;font-size:14px}nav b{margin-right:auto}
a{color:#115e79}h1,h2,h3{line-height:1.17;letter-spacing:-.03em}h1{font-size:clamp(34px,5vw,54px);margin:18px 0}h2{font-size:28px;margin:7px 0 16px}h3{font-size:20px}small{display:block;color:#126856;font-weight:700;letter-spacing:.11em;margin-top:42px}
p,li{max-width:82ch}figure,.scroll,aside{background:white;border:1px solid #d6dee3;border-radius:10px;margin:15px 0;overflow:auto}figure,aside{padding:18px}aside{border-left:5px solid #008363;background:#ebf7f1}table{width:100%;font-variant-numeric:tabular-nums;border-collapse:collapse;white-space:nowrap;text-align:right}td,th{padding:10px 14px;border-bottom:1px solid #e1e7e9}th{color:#455966;font-size:14px}td:first-child,th:first-child{text-align:left}tr:last-child td{border:0}
svg{width:100%;min-width:560px;display:block}text{font:15px system-ui;fill:#475e6d}button{cursor:pointer;background:white;border:1px solid #ccd8dd;border-radius:6px;padding:8px 11px;font:inherit;font-size:14px;margin:2px}button[aria-pressed=false]{opacity:.45;text-decoration:line-through}
code{font-size:.95em;color:#12485b}summary{cursor:pointer;color:#135c78;font-weight:650}img{width:100%}details{margin:14px 0}
@media print{body{background:white;font-size:12px}figure,.scroll,aside{break-inside:avoid}svg{min-width:0}nav,button{display:none}td,th{font-size:11px;padding:5px}}
</style><main>
<nav><b>EEEE4064 &nbsp; / &nbsp; CW2</b><a href="#run">Run</a><a href="#seek">Seek</a><a href="#freq">Frequency</a><a href="#trials">Tuning</a><a href="guide.html">Concept guide ↗</a></nav>
<small>HDD POSITION CONTROL &nbsp; / &nbsp; EXECUTION REPORT</small>
<h1>Five ways to move 10 mm</h1>
<p>All five designs meet the specification. For the shortest seek, choose <b>C · Reduced feedback</b>. It settles in <b>26.06 ms</b> with 1.77% overshoot and 6.24 V peak. If drive voltage takes priority, B saves 2.26 V at the cost of 10.72 ms.</p>
"""
rows=[]
for j,(ts,os,v,cmd) in enumerate(a['sl']):
    rows.append([letter(j)+' · '+names[j],f'{ts:.2f}',f'{os:.2f}',f'{v:.2f}',f"{a['BW'][j,0]:.1f}",'Pass' if ts<=45 and os<=4 and v<=12 else 'Fail'])
html+=table('Simulink|Settle (ms)|OS (%)|Peak (V)|BW (rad/s)|Result',rows)
html+="""
<small id="run">01 &nbsp; / &nbsp; REPRODUCE</small><h2>Run the script once</h2>
<ol><li>Extract <a href="submission.zip">submission.zip</a>. Set MATLAB’s current folder to the two extracted files. Use Control System Toolbox and Simulink.</li>
<li>Run <code>HDD_Control</code> in a fresh workspace. The script clears variables and closes figures, computes the gains, runs <a href="HDD_Seek.slx">HDD_Seek.slx</a> and produces three figures.</li>
<li>Inspect <code>results</code> and <code>delta</code>. Each row of <code>M{j}</code> (MATLAB) or <code>S{j}</code> (Simulink) records head position in metres, applied volts and requested volts. The time vector <code>t</code> is in seconds.</li></ol>
<p>The exported model targets R2025a. These runs used R2026b. The report records the default run. If you retune <a href="HDD_Control.m">the script</a>, use its newly generated results.</p>
<details><summary>Follow a signal through the Simulink model</summary>
<p>The target drives five independent plants. Inside each subsystem, the compensator has state matrices F, G, H, D from <code>design(j)</code>. The three logging lines join the vertical Mux at the right. Only the head measurement returns to the controller.</p>
<h3>A, C and E · Feedback</h3><p>v = G꜀ y &nbsp; · &nbsp; u = sat(Nr − v). The plant has an integrator, so N = dcgain(G꜀) gives unit closed-loop DC gain. E updates v at 2 kHz and holds it between samples.</p>
<img src="development/feedback.png" alt="C Simulink feedback subsystem">
<h3>B and D · Forward</h3><p>v = G꜀(y − r) &nbsp; · &nbsp; u = sat(−v). The command enters the compensator. Its feedthrough now determines the initial voltage.</p>
<img src="development/forward.png" alt="B Simulink forward subsystem"></details>
<details><summary>Trace the tuning choices to the code</summary>
<p>The nominal 4% and 45 ms limits suggest ζ ≥ 0.716 and decay ≥ 86.9 s⁻¹ from a second-order estimate. The chosen pairs are −100 ± 70j and −110 ± 695j. The latter stays near the flexible mode. Moving it further left can cost drive voltage. The limited simulation decides whether the complete response passes.</p>
<p>In <code>makeController</code>, <code>place</code> gives K = [−42.50, 288.412, −4.958, −0.241] in the original state order. A and B estimate all four states with poles −300, −440, −550 and −650. C and D estimate motor position and both velocities with poles −500, −700 and −900. They store z = b̂ − Ly, so the measured head position enters the reconstructed state without numerical differentiation.</p>
<p>For E the held plant is discretised first. Both sets of poles map through exp(pT). K and L are recomputed from the discrete matrices, including the measured row of B<sub>d</sub>. The continuous Simulink plant still moves between samples.</p></details>
<small id="seek">02 &nbsp; / &nbsp; LIMITED SEEK</small><h2>When does the head stay on track?</h2>
<p>All runs start from rest with zero controller state. The 2% test uses the first sample after the last excursion outside 9.8–10.2 mm through 120 ms. The vertical line marks 45 ms. The overshoot ceiling is 10.4 mm.</p>
<p>Toggle a design to isolate it across the charts. E is dashed and closely follows C.</p>
"""
for j in range(5):html+=f'<button aria-pressed="true" onclick="toggle(this,{j})">{letter(j)} {names[j]}</button>'
html+=plot('Head position (mm) · time (ms)',t,[r[:,0]*1000 for r in runs],[0,10,20,30,40,45,50,60,70],[0,2,4,6,8,10,11],True)
html+=plot('Settling detail (mm) · time (ms)',t,[r[:,0]*1000 for r in runs],[20,25,30,35,40,45,50,55,60],[9.4,9.6,9.8,10,10.2,10.4],True)
html+=plot('Applied voltage (V) · time (ms)',t,[r[:,1] for r in runs],[0,5,10,15,20,25,30,35,40],[-12,-8,-4,0,4,8,12])
html+="""
<p>Routing the command through the compensator slows the full observer by 5.16 ms and the reduced observer by 5.92 ms. In return, B and D both lower peak voltage and overshoot. No nominal command reaches ±12 V. The tuning trial below tests the limiter under clipping.</p>
<aside><b>Implementation check.</b> MATLAB and Simulink give identical figures at the precision shown. Across all 6,001 samples per design, the largest discrepancies were 5.91 × 10⁻¹³ m and 1.93 × 10⁻¹⁰ V or less. Continuous designs use 20 μs RK4 in both implementations. E uses exact held-input propagation in MATLAB and ode4 in Simulink.</aside>
<small id="freq">03 &nbsp; / &nbsp; LINEAR RESPONSE</small><h2>Faster tracking comes with a noise trade-off</h2>
<p>The small-signal tracking channel is head position divided by target position, with the limiter inactive. Bandwidth is the first 3 dB drop from DC. E uses the sampled response below its 6,283 rad/s Nyquist limit.</p>
"""
html+=plot('Head / target (dB) · angular frequency (rad/s)',w,a['mag'],[1,10,100,500,1000,4000],[-105,-80,-60,-40,-20,-3,5],log=True)
html+=plot('Tracking phase (degrees) · angular frequency (rad/s)',w,a['phaseDeg'],[1,10,100,500,1000,4000],[-480,-360,-240,-120,0],log=True)
html+='<p>C tracks up to 125.5 rad/s at the −3 dB criterion, compared with 92.7 for B. Near 647 rad/s, C has a local peak of −12.85 dB. It still attenuates motion there. A and B share poles but their different tracking zeros give different bandwidths.</p>'
html+=plot('Drive / sensor noise (mV per μm) · angular frequency (rad/s)',w,a['noise'],[1,10,100,500,1000,4000],[0,.2,.4,.6,.8],log=True)
html+="""
<p>With a fixed reference and additive sensor noise n, U/n = −G꜀/(1 + GₚG꜀). A and B overlap, as do C and D. At 3,000 rad/s a 1 μm sinusoid produces 0.107 mV in A/B, 0.127 mV in C/D and 0.169 mV in E. These are single-frequency gains. Total noise power depends on the sensor spectrum.</p>
<small id="trials">04 &nbsp; / &nbsp; MATLAB SENSITIVITY TRIALS</small><h2>Does a reduced observer always spike?</h2>
<p>Hold the forward path and K fixed. Move the observer poles as −α × [1, 1.4, 1.8]. At rest, D’s initial request is D<sub>c</sub>r, where D<sub>c</sub> is the compensator feedthrough. Its sign can change with the observer gain.</p>
"""
html+=trials('α (s⁻¹)|Initial (V)|Settle (ms)|OS (%)|Applied peak (V)|Demand peak (V)',a['sensitivity'])
html+="""
<p>At α = 800 the motor initially pushes the wrong way and clips at −12 V. At 500 the initial request is just +0.46 V. A spike depends on tuning and the reference path. C starts at Nr instead. Comparing A with C also changes pole locations, so the time saving cannot be attributed to observer order alone.</p>
<h2>How much does sampling cost?</h2>
<p>Redesign the digital gains at each interval. The plant input is held between updates. Each row includes intersample motion on the 20 μs integration grid.</p>
"""
html+=trials('Period (ms)|Settle (ms)|OS (%)|Applied peak (V)|Demand peak (V)',a['sampled'])
html+="""
<p>At 0.5 ms, E uses 2,000 updates per second and takes only 0.06 ms longer than C. At 2 ms, the seek takes 1.04 ms longer than C and still passes. The model assumes no computation delay, quantisation or parameter uncertainty. Hardware selection would also need those limits.</p>
<aside><b>Decision.</b> C is fastest in the specified test and retains 5.76 V of voltage headroom. Choose E for a sampled implementation if the measured noise spectrum permits the higher drive gain. B offers the largest voltage margin and lowest overshoot.</aside>
<footer><a href="Coursework%202%20Guidelines.pdf">Brief</a><a href="EEEE4064%20Coursework%202%20Marking%20Rubric.pdf">Rubric</a><a href="guide.html#frequency">Frequency concepts</a><a href="#">Back to results ↑</a></footer>
</main><script>
function toggle(button,j){
 const hide=button.getAttribute('aria-pressed')==='true'
 button.setAttribute('aria-pressed',String(!hide))
 document.querySelectorAll('.l'+j).forEach(p=>p.style.display=hide?'none':'')
}
</script></html>"""
for n in ['feedback','forward']:
    html=html.replace('development/'+n+'.png','data:image/png;base64,'+base64.b64encode(Path('release/'+n+'.png').read_bytes()).decode())
Path('../execution.html').write_text(html,encoding='utf-8')

