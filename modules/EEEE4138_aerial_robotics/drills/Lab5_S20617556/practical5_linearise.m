% Practical 5 Sections 1-4: hover model, ranks, channel gains, full local K.
% practical5_run calls practical4_setup before this script.
% For a separate design check, run practical4_setup first.
% Do not call clear, change the aircraft parameters or overwrite allocation A.
Jx=Jdiag(1);Jy=Jdiag(2);Jz=Jdiag(3);

%% 1 Hover perturbation model  (X = [N E D u v w phi theta psi p q r]')
% Inputs dU = [dT Mx My Mz]' in N and N m. Equilibrium: level hover, T0 = m_nom*g.
Ahover=zeros(12,12);
Ahover(1,4)=1;  Ahover(2,5)=1;  Ahover(3,6)=1;      % dN/dt=u, dE/dt=v, dD/dt=w
Ahover(4,8)=-g;                                       % du/dt = -g*theta (nose down -> +u)
Ahover(5,7)= g;                                       % dv/dt = +g*phi   (roll right -> +v)
Ahover(7,10)=1; Ahover(8,11)=1; Ahover(9,12)=1;     % Euler rates = body rates at hover

Bhover=zeros(12,4);
Bhover(6,1)=-1/m_nom;                                 % dw/dt = -dT/m  (more thrust -> up)
Bhover(10,2)=1/Jx; Bhover(11,3)=1/Jy; Bhover(12,4)=1/Jz;

Chover=zeros(4,12);                                   % y = [N E D psi]'
Chover(1,1)=1; Chover(2,2)=1; Chover(3,3)=1; Chover(4,9)=1;
Dhover=zeros(4,4);

assert(Bhover(6,1)<0,'Positive thrust perturbation must give negative Down acceleration.');
eigOpen=eig(Ahover);                                  % all zero: 12 integrators in chains

%% 2 Controllability and observability
Co=[]; Ob=[];
for j=0:11
    Co=[Co Ahover^j*Bhover];                          %#ok<AGROW>  12 x 48
    Ob=[Ob; Chover*Ahover^j];                         %#ok<AGROW>  48 x 12
end
sc=svd(Co); so=svd(Ob);
tolC=max(size(Co))*eps(max(sc));
tolO=max(size(Ob))*eps(max(so));
rankC=sum(sc>tolC); rankO=sum(so>tolO);
disp([rankC rankO]);
disp([tolC tolO]);
assert(rankC==12 && rankO==12,'Hover model should be controllable and observable.');
% Optional robustness of the rank count to the tolerance
rankCheck=[sum(sc>tolC/100) sum(sc>tolC*100); sum(so>tolO/100) sum(so>tolO*100)];

%% 3 Channel gains: poles -a,-b on s^2 + k2 s + k1  ->  k1 = a*b, k2 = a+b
pXY=[0.70 0.70]; pD=[1.00 1.00]; pA=[6.00 6.00];     % pole magnitudes (poles are -p)
kXY=prod(pXY); dXY=sum(pXY);                          % 0.49 s^-2, 1.40 s^-1
kD =prod(pD);  dD =sum(pD);                           % 1.00 s^-2, 2.00 s^-1
kA =prod(pA);  dA =sum(pA);                           % 36   s^-2, 12   s^-1

%% 4 Full local K at yaw 0 (dU = -K*dX) and closed-loop check
% dT  = -m_nom*aD,   aD = -kD*D - dD*w
% Mx  = Jx*(kA*(phiRef-phi)   - dA*p),  phiRef   =  aE/g = (-kXY*E - dXY*v)/g
% My  = Jy*(kA*(thetaRef-theta)- dA*q), thetaRef = -aN/g = ( kXY*N + dXY*u)/g
% Mz  = Jz*(kA*(0-psi)        - dA*r)
K=zeros(4,12);
K(1,[3 6])=-m_nom*[kD dD];
K(2,[2 5 7 10])=Jx*[kA*kXY/g kA*dXY/g kA dA];
K(3,[1 4 8 11])=Jy*[-kA*kXY/g -kA*dXY/g kA dA];
K(4,[9 12])=Jz*[kA dA];
closedLoopPoles=eig(Ahover-Bhover*K);
disp(closedLoopPoles);
assert(all(real(closedLoopPoles)<0));

if ~exist('results','dir'),mkdir('results');end
save(fullfile('results','hover_design.mat'),'Ahover','Bhover','Chover',...
 'Dhover','K','sc','so','tolC','tolO','rankC','rankO','closedLoopPoles',...
 'kXY','dXY','kD','dD','kA','dA');
