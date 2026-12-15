% Nicholas Khor
%% EEEE4064 CW2 | HDD position control
% Run this script with HDD_Seek.slx in the same directory. All states start
% at rest. MATLAB integrates the physical plant independently of Simulink.
clearvars
close all
seek = 0.010;                % m, positive step at t = 0
Vlim = 12;                   % V, symmetric amplifier
OSmax = 4;                   % percent
TsMax = 45e-3;               % s
tol = 0.02;                  % relative to the target, not the final sample
dt = 20e-6;                  % s, common integration and logging grid
duration_s = 0.12;
t = (0:dt:duration_s)';
A = [0 0 1 0; 0 0 0 1; -12500 12500 -512.5 0; 5e5 -5e5 0 -205];
B = [0;0;60;0];
C = [0 1 0 0];               % only the head position is sensed
P = ss(A,B,C,0);
assert(rank(ctrb(A,B))==4 && rank(obsv(A,C))==4)
%% Pole selection | keep the flexible pair near the mechanical mode
% A second-order envelope gives a starting decay rate and damping ratio.
% Tune both pairs, then verify the full seek including all observer modes.
zetaMin = -log(OSmax/100)/hypot(pi,log(OSmax/100));
sigmaMin = -log(tol)/TsMax;
sigma = ceil(1.14*sigmaMin/10)*10;
zeta = max(zetaMin,1/sqrt(1+0.70^2));
wd = sigma*sqrt(1-zeta^2)/zeta;
p = [-sigma+1i*wd -sigma-1i*wd -1.1*sigma+[1i -1i]*695];
qFull = -sigma*[3 4.4 5.5 6.5];
qRed = -sigma*[5 7 9];       % test the effect of this choice below
sample_s = 25*dt;             % 0.5 ms, exact grid multiple
labels = ["A Full FB";"B Full FW";"C Reduced FB";"D Reduced FW";"E Digital FB"];
design(1) = makeController(P,p,qFull,false);
design(2) = design(1);
design(3) = makeController(P,p,qRed,true);
design(4) = design(3);
% E repeats C with zero-order hold and pole placement in the z plane.
Pd = c2d(P,sample_s,'zoh');
design(5) = makeController(Pd,exp(p*sample_s),exp(qRed*sample_s),true);
disp('Continuous K, full observer gain, reduced gain and digital K')
disp(design(1).K), disp(design(1).L), disp(design(3).L), disp(design(5).K)
%% Independent nonlinear simulation and linear frequency channels
% FB uses u = sat(Nr - Gc y). FW uses u = sat(-Gc(y-r)).
% Gc is the L11 compensator. Its internal feedback uses its own state
% feedback term. The physical plant always receives the limited voltage.
w = logspace(0,log10(min(4000,0.95*pi/sample_s)),2000);
for j = 1:5
    forward = ismember(j,[2 4]);
    d = design(j);
    M{j} = integrateSeek(P,d,forward,seek,Vlim,t);
    mat(j,:) = measure(M{j},t,seek,tol);
    plant = P;
    if j==5, plant=Pd; end
    Gc = ss(d.F,d.G,d.H,d.D,plant.Ts);
    if forward
        T = feedback(plant*Gc,1);
    else
        T = d.N*feedback(plant,Gc);
    end
    % A sensor perturbation n adds to y. Both reference paths share U/n.
    Un = -feedback(Gc,plant);
    assert(isstable(T) && abs(dcgain(T)-1)<1e-5)
    BW(j,1) = bandwidth(T);
    mag(j,:) = 20*log10(abs(reshape(freqresp(T,w),1,[])));
    phaseDeg(j,:) = unwrap(angle(reshape(freqresp(T,w),1,[])))*180/pi;
    noise(j,:) = abs(reshape(freqresp(Un,w),1,[]))*1e-3; % mV per micrometre
    noise3k(j,1) = abs(freqresp(Un,3000))*1e-3;
end
disp(mat)
%% Run the exported Simulink model with identical initial conditions
result = sim('HDD_Seek');
assert(max(abs(result.tout-t))<1e-10)
for j=1:5
    S{j}=result.get(sprintf('run%d',j));
    sl(j,:)=measure(S{j},t,seek,tol);
    delta(j,:)=max(abs(M{j}-S{j}),[],1);
end
pass = sl(:,1)<=1000*TsMax & sl(:,2)<=OSmax & sl(:,3)<=Vlim;
results = table(labels,mat(:,1),sl(:,1),mat(:,2),sl(:,2),mat(:,3),sl(:,3),sl(:,4),BW,noise3k,pass,...
    'VariableNames',{'Design','M_ms','SL_ms','M_OSpct','SL_OSpct','M_V','SL_V','Demand_V','BW_rad_s','Noise_mV_um','Pass'});
disp(results)
disp('Maximum absolute MATLAB-Simulink differences [m, V, V]')
disp(delta)
%% Check tuning sensitivity under the same seek
% Accelerating the reduced observer can increase instantaneous feedthrough.
rates = [3 5 8];
for j=1:numel(rates)
    d=makeController(P,p,-sigma*rates(j)*[1 1.4 1.8],true);
    trial=integrateSeek(P,d,true,seek,Vlim,t);
    sensitivity(j,:)=[rates(j)*sigma trial(1,3) measure(trial,t,seek,tol)];
end
disp('Reduced FW [slowest decay, initial demand, ms, OS%, peak applied, peak demand]')
disp(sensitivity)
intervals=dt*[10 25 50 100];
for j=1:numel(intervals)
    h=intervals(j);
    d=makeController(c2d(P,h,'zoh'),exp(p*h),exp(qRed*h),true);
    trial=integrateSeek(P,d,false,seek,Vlim,t);
    sampled(j,:)=[h*1000 measure(trial,t,seek,tol)];
end
disp('Digital FB [sample ms, settling ms, OS%, peak applied, peak demand]')
disp(sampled)
%% Seek comparison | each column pair uses the same r, limit and grid
colors = [0 .34 .57; .8 .33 .05; 0 .5 .33; .59 .24 .64; .33 .34 .39];
figure('Name','Limited seek | implementation checks','Position',[50 40 1100 920])
tiledlayout(5,2,'TileSpacing','compact')
for j=1:5
    for col=1:2
        nexttile
        scale=1;
        if col==1, scale=1000; end
        plot(t*1000,M{j}(:,col)*scale,'Color',colors(j,:),'LineWidth',1.6)
        hold on
        idx=1:100:numel(t);
        plot(1000*t(idx),S{j}(idx,col)*scale,'ko','MarkerSize',3)
        grid on
        xlim([0 75])
        if col==1
            yline(1000*seek*[1-tol 1+tol],':')
            xline(TsMax*1000,'--')
            ylabel(labels(j))
            if j==1, title('Head (mm) | line MATLAB, circles Simulink'), end
        else
            yline([-Vlim Vlim],'r:')
            ylim(1.1*[-Vlim Vlim])
            if j==1, title('Applied voltage (V) | red limits'), end
        end
        if j==5, xlabel('Time (ms)'), end
    end
end
figure('Name','Which response stays inside the band?')
hold on
for j=1:5
    plot(t*1000,S{j}(:,1)*1000,'Color',colors(j,:),'LineWidth',1.4)
end
legend(labels,'Location','southeast','AutoUpdate','off')
yline(1000*seek*[1-tol 1+tol],'k--')
yline(1000*seek*(1+OSmax/100),'r:')
xline(TsMax*1000,'k:')
axis([15 65 1000*seek*.94 1000*seek*1.05])
xlabel('Time (ms)'), ylabel('Head position (mm)'), grid on
%% Frequency response | linear, E measured only at sampling instants
figure('Name','Tracking and sensor noise','Position',[60 45 950 820])
tiledlayout(3,1)
for k=1:3
    nexttile
    for j=1:5
        if k==3 && ismember(j,[2 4]), continue, end
        if k==1, Y=mag; elseif k==2, Y=phaseDeg; else, Y=noise; end
        semilogx(w,Y(j,:),'Color',colors(j,:),'LineWidth',1.5)
        hold on
    end
    grid on
    if k==1
        ylabel('Head / target (dB)')
        legend(labels,'Location','southwest','AutoUpdate','off')
        yline(-3,'k:')
    elseif k==2
        ylabel('Phase (deg)')
    else
        ylabel('Voltage / noise (mV/um)')
        legend('A and B','C and D','E','Location','best')
        xlabel('Angular frequency (rad/s)')
    end
end
%% Interpretation of the nominal experiment
% C is my choice when minimum settling time is the priority. It retains
% more than 5 V of margin and its local ringing stays inside the band after
% 26.06 ms. B is the lower-voltage alternative with less overshoot.
% A/B and C/D each share a feedback loop. Changing where r enters changes
% tracking zeros but leaves the measurement noise channel unchanged.
% C/D use different observer poles from A/B, so the gain in speed cannot
% be attributed to observer order alone. The 800/s trial even clips at
% -12 V. A small settling time alone would hide that initial demand.
% E is only about 0.06 ms slower than C at 0.5 ms sampling. It has higher
% sensor-to-drive gain at 3000 rad/s, so a digital implementation needs a
% noise specification before one can claim equivalent performance.
% MATLAB and Simulink agree to the reporting precision. E uses exact ZOH
% propagation in MATLAB versus fixed-step ode4 in Simulink, which accounts
% for the small numerical differences. No computation delay is included.
times=sl(:,1);
times(~pass)=Inf;
[~,fastest]=min(times);
if any(pass)
    fprintf('Fastest passing Simulink seek = %s, %.2f ms\n',labels(fastest),sl(fastest,1))
else
    warning('No design met every requirement. Retune before selecting one.')
end
%% Local functions
function d = makeController(P,p,q,reduced)
[A,B,C,~] = ssdata(P);
K = place(A,B,p);
if reduced
    % y=x2, b=[x1 x3 x4]'. Store z=bhat-L*y so no derivative is needed.
    i=[1 3 4];
    L=place(A(i,i)',A(2,i)',q)';
    Fo=A(i,i)-L*A(2,i);
    Go=A(i,2)-L*A(2,2)+Fo*L;
    J=B(i)-L*B(2);         % B(2) generally nonzero after ZOH
    H=K(i);
    D=K(2)+H*L;            % instantaneous path from measured signal
else
    L=place(A',C',q)';
    Fo=A-L*C;
    Go=L;
    J=B;
    H=K;
    D=0;
end
% Close the observer's internal input around -v, with v=Hz+D*measurement.
F=Fo-J*H;
G=Go-J*D;
N=dcgain(ss(F,G,H,D,P.Ts)); % integrator in plant gives unit DC tracking
d=struct('F',F,'G',G,'H',H,'D',D,'N',N,'K',K,'L',L,'T',P.Ts);
end

function out = integrateSeek(P,d,fw,r,limit,t)
% RK4 integrates continuous states. A discrete controller reads y[k],
% computes the current output, then advances its state exactly once per hit.
[A,B,C,~]=ssdata(P);
h=t(2)-t(1);
z=zeros(size(d.F,1),1);
x=zeros(4,1);
out=zeros(numel(t),3);
feed=(~fw)*d.N*r;
if d.T>0
    stride=round(d.T/h);
    assert(stride>=1 && abs(stride*h-d.T)<1e-12)
    Ph=c2d(P,h,'zoh');
    Ah=Ph.A; Bh=Ph.B;
    for k=1:numel(t)
        if mod(k-1,stride)==0
            m=C*x-fw*r;
            cmd=feed-d.H*z-d.D*m;
            u=max(-limit,min(limit,cmd));
            z=d.F*z+d.G*m;
        end
        out(k,:)=[C*x u cmd];
        x=Ah*x+Bh*u;
    end
else
    state=[x;z];
    L=[A zeros(4,numel(z));d.G*C d.F];
    drive=[B;zeros(size(z))];
    offset=[zeros(4,1);-d.G*fw*r];
    gain=[d.D*C d.H];
    bias=feed+d.D*fw*r;
    rhs=@(v) L*v+offset+drive*max(-limit,min(limit,bias-gain*v));
    for k=1:numel(t)
        cmd=bias-gain*state;
        out(k,:)=[state(2) max(-limit,min(limit,cmd)) cmd];
        k1=rhs(state);
        k2=rhs(state+h*k1/2);
        k3=rhs(state+h*k2/2);
        k4=rhs(state+h*k3);
        state=state+h*(k1+2*k2+2*k3+k4)/6;
    end
end
end

function m = measure(data,t,r,tol)
last=find(abs(data(:,1)-r)>tol*abs(r),1,'last');
if isempty(last), ts=0;
elseif last==numel(t), ts=Inf;
else, ts=t(last+1);
end
m=[1000*ts 100*max(0,max(data(:,1)/r)-1) max(abs(data(:,2))) max(abs(data(:,3)))];
end
