function r=practical4_reference(t,caseId)
% Implement Cases 1=A, 2=B, 3=C using Practical 4 Sections 2 and 3.
% r=[N;E;D;VN;VE;VD;AN;AE;AD;yaw_unwrapped;yaw_rate].
%
% Every branch fills the same five things: p, v, a (3x1 each), yaw, yawRate.
% One line at the end stacks them, so every path returns a full 11x1 r.
% quintic_timing clamps s to [0,1], so after a segment ends it holds its
% endpoint with zero velocity/acceleration (that gives the final hold for free).

p=zeros(3,1); v=zeros(3,1); a=zeros(3,1); yaw=0; yawRate=0;

if caseId==1
    % ---------- Case A: circle, R = 25, centred on the origin ----------
    R=25;
    if t<60
        % Climb at (N,E)=(25,0) from h=0 to h=100 in 60 s, facing the centre
        [p,v,a]=segment([R;0;0],[R;0;-100],t,0,60);
        yaw=pi; yawRate=0;
    else
        % One lap: alpha goes 0 -> 2*pi with quintic timing over 120 s
        [S,Sd,Sdd]=quintic_timing(t,60,120);
        al=2*pi*S; ald=2*pi*Sd; aldd=2*pi*Sdd;
        [p,v,a]=circlePoint(R,al,ald,aldd,-100,0,0);
        yaw=pi+al; yawRate=ald;            % pi+alpha points at the centre
    end

elseif caseId==2
    % ---------- Case B: helix -> radial transfer -> circle ----------
    if t<630
        % Five-turn helix, R = 20. The angle is tied to height: one turn per 20 m
        [h,vh,ah]=helixHeight(t);
        al=2*pi*h/20; ald=2*pi*vh/20; aldd=2*pi*ah/20;
        [p,v,a]=circlePoint(20,al,ald,aldd,-h,-vh,-ah);   % NED: D = -h
        yaw=pi+al; yawRate=ald;
    elseif t<660
        % Radial transfer: straight out from R = 20 to R = 25, still facing the centre
        [p,v,a]=segment([20;0;-100],[25;0;-100],t,630,30);
        yaw=11*pi; yawRate=0;
    else
        % One more lap at R = 25, continuing from alpha = 10*pi (yaw 11*pi -> 13*pi)
        [S,Sd,Sdd]=quintic_timing(t,660,120);
        al=10*pi+2*pi*S; ald=2*pi*Sd; aldd=2*pi*Sdd;
        [p,v,a]=circlePoint(25,al,ald,aldd,-100,0,0);
        yaw=pi+al; yawRate=ald;
    end

else
    % ---------- Case C: square, side 50 m at h = 100 ----------
    corners=[0 0; 50 0; 50 50; 0 50; 0 0];
    if t<60
        % Climb straight up from the origin in 60 s
        [p,v,a]=segment([0;0;0],[0;0;-100],t,0,60);
    else
        % Sides k=1..4, each 30 s, starting at t0 = 60, 90, 120, 150
        k=min(4,floor((t-60)/30)+1);
        t0=60+30*(k-1);
        A=[corners(k,:)';-100]; B=[corners(k+1,:)';-100];
        [p,v,a]=segment(A,B,t,t0,30);
    end
    yaw=0; yawRate=0;                       % always facing North
end

r=[p;v;a;yaw;yawRate];
end

function [p,v,a]=segment(A,B,t,t0,D)
% Straight line A -> B with quintic timing: rest-to-rest
[S,Sd,Sdd]=quintic_timing(t,t0,D);
p=A+(B-A)*S;
v=(B-A)*Sd;
a=(B-A)*Sdd;
end

function [h,vh,ah]=helixHeight(t)
% Case B height law [P4 §3]. Climb speed vh ramps 0 -> vc (0-30 s), holds vc,
% then ramps vc -> 0 (600-630 s). quintic_timing's Sdot is already S'(s)/30.
vc=1/6;
if t<30
    [S,Sd]=quintic_timing(t,0,30); s=min(1,max(0,t/30));
    h=vc*30*Iint(s); vh=vc*S; ah=vc*Sd;
elseif t<600
    h=2.5+vc*(t-30); vh=vc; ah=0;
else
    [S,Sd]=quintic_timing(t,600,30); s=min(1,max(0,(t-600)/30));
    h=97.5+vc*30*(s-Iint(s)); vh=vc*(1-S); ah=-vc*Sd;
end
end

function I=Iint(s)
% I(s) = integral of S from 0 to s
I=2.5*s^4-3*s^5+s^6;
end

function [p,v,a]=circlePoint(R,al,ald,aldd,pD,vD,aD)
% Point on a circle of radius R at angle al, plus its NED derivatives.
% Accel = centripetal (the ald^2 terms) + tangential (the aldd terms).
c=cos(al); s=sin(al);
p=[ R*c;            R*s;            pD];
v=[-R*s*ald;        R*c*ald;        vD];
a=[-R*c*ald^2-R*s*aldd; -R*s*ald^2+R*c*aldd; aD];
end
