function check_practical4_reference(refFun)
% Checks timing, geometry, derivatives, headings and joins at selected samples.
% Optional function handle is used for independent checking of the helper.
if nargin==0,refFun=@practical4_reference;end
tol=1e-7; durations=[190 790 190];
for c=1:3
 for t=linspace(0,durations(c),101),sample(t,c);end
 if c==1
  joins=[60 180];ts=[10 40 75 105 135 165 185];
  expected(0,c,[25;0;0],pi);expected(30,c,[25;0;-50],pi);
  expected(60,c,[25;0;-100],pi);expected(120,c,[-25;0;-100],2*pi);
  expected(180,c,[25;0;-100],3*pi);
  for t=linspace(60,180,21)
   r=sample(t,c);s=(t-60)/120;angle=2*pi*shape(s);
   expected(t,c,[25*cos(angle);25*sin(angle);-100],pi+angle);
  end
 elseif c==2
  joins=[30 600 630 660 780];ts=[5 25 100 590 615 640 700 785];
  expected(0,c,[20;0;0],pi);
  for v=[30 315 600 630;2.5 50 97.5 100]
   angle=2*pi*v(2)/20;
   expected(v(1),c,[20*cos(angle);20*sin(angle);-v(2)],pi+angle);
  end
  expected(645,c,[22.5;0;-100],11*pi);
  expected(660,c,[25;0;-100],11*pi);
  expected(720,c,[-25;0;-100],12*pi);
  expected(780,c,[25;0;-100],13*pi);
  for t=linspace(0,630,41)
   r=sample(t,c);assert(abs(norm(r(1:2))-20)<tol,'Helix radius is incorrect.');
   assert(abs(r(10)-(pi-2*pi*r(3)/20))<tol,'Helix yaw/height relation is incorrect.');
   assert(norm(r(1:2)-20*[cos(r(10)-pi);sin(r(10)-pi)])<tol,'Helix position and heading disagree.');
  end
  for t=linspace(660,780,21)
   angle=10*pi+2*pi*shape((t-660)/120);
   expected(t,c,[25*cos(angle);25*sin(angle);-100],pi+angle);
  end
 else
  joins=[60 90 120 150 180];ts=[10 40 75 105 135 165 185];
  expected(0,c,[0;0;0],0);expected(30,c,[0;0;-50],0);
  corners=[0 0;50 0;50 50;0 50;0 0];
  for k=1:5
   t=60+30*(k-1);expected(t,c,[corners(k,:)';-100],0);
   r=sample(t,c);assert(norm(r(4:9))<tol,'Square corners must be at rest with zero acceleration.');
  end
  for k=1:4
   for s=[.25 .5 .75]
    pos=corners(k,:)'+(corners(k+1,:)-corners(k,:))'*shape(s);
    expected(60+30*(k-1+s),c,[pos;-100],0);
   end
  end
 end
 for t=ts
  h=1e-3;r=sample(t,c);rp=sample(t+h,c);rm=sample(t-h,c);
  assert(norm((rp(1:3)-rm(1:3))/(2*h)-r(4:6))<1e-5,...
   'Case %d at t=%g: position and velocity disagree.',c,t);
  assert(norm((rp(4:6)-rm(4:6))/(2*h)-r(7:9))<1e-5,...
   'Case %d at t=%g: velocity and acceleration disagree.',c,t);
  assert(abs((rp(10)-rm(10))/(2*h)-r(11))<1e-5,...
   'Case %d at t=%g: yaw and yaw rate disagree.',c,t);
 end
 for t=joins
  rp=sample(t+1e-7,c);rm=sample(t-1e-7,c);
  assert(norm(rp-rm)<1e-4,'Case %d has a reference or yaw jump at t=%g.',c,t);
 end
 r0=sample(0,c);assert(norm(r0(4:9))<tol && abs(r0(11))<tol,'Start at rest.');
 tf=durations(c);rf=sample(tf,c);
 for t=[tf-10 tf-5 tf tf+1]
  r=sample(t,c);assert(norm(r-rf)<tol,'Final hold is incorrect.');
 end
 assert(norm(rf(4:9))<tol && abs(rf(11))<tol,'End at rest.');
end
fprintf('Reference checks passed at the sampled times. Inspect the reference plots as well.\n');
 function r=sample(t,c)
  r=refFun(t,c);
  assert(isnumeric(r) && isreal(r) && isequal(size(r),[11 1]) && all(isfinite(r)),...
   'Case %d at t=%g must return a finite real 11-by-1 vector.',c,t);
 end
 function expected(t,c,pos,yaw)
  r=sample(t,c);
  assert(norm(r(1:3)-pos)<tol && abs(r(10)-yaw)<tol,...
   'Case %d at t=%g: prescribed position or unwrapped yaw is incorrect.',c,t);
 end
end
function S=shape(s)
S=10*s^3-15*s^4+6*s^5;
end
