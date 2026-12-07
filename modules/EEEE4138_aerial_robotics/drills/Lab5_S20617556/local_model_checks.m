%% Local-model limits: linear prediction vs nonlinear, fixed K vs heading, distance from hover.
practical4_setup
practical5_linearise
Acl=Ahover-Bhover*K;

% (a) Linear prediction of the two small-command checks at t = 10 s.
% A constant position reference xr gives dX = X - xr, so X(t) = xr + expm(Acl t)(X0 - xr).
xr1=zeros(12,1); xr1(3)=-0.2;  x1=xr1+expm(Acl*10)*(-xr1);
xr2=zeros(12,1); xr2(1)= 0.2;  x2=xr2+expm(Acl*10)*(-xr2);
linPred=table(["1 small climb";"2 North, yaw 0"],[x1(3);x2(1)],...
    'VariableNames',{'Check','LinearPrediction_m'});
disp(linPred)

% (b) Fixed yaw-0 K applied with the aircraft at heading psi0.
% Linearising at yaw psi0 rotates the body velocity into N/E: [Ndot;Edot] = Rz(psi0)*[u;v].
psis=[0 pi/4 pi/2 3*pi/4 pi];
maxRe=zeros(size(psis));
for i=1:numel(psis)
    c=cos(psis(i)); s=sin(psis(i));
    Ap=Ahover; Ap(1:2,4:5)=[c -s; s c];
    maxRe(i)=max(real(eig(Ap-Bhover*K)));
end
fixedK=table(psis(:),rad2deg(psis(:)),maxRe(:),'VariableNames',{'psi0_rad','psi0_deg','MaxRealPole'});
disp(fixedK)

% (c) How far from hover each SF run goes (all tilt the linear model assumes is small)
runs={'case1_nominal','case2_nominal','case3_nominal','case1_payload','case1_drag'};
far=zeros(numel(runs),5);
for i=1:numel(runs)
    S=load(fullfile('results',['SF_' runs{i}],'run.mat'),'result'); R=S.result;
    tilt=acos(cos(R.X(:,7)).*cos(R.X(:,8)));
    far(i,:)=[rad2deg(max(abs(R.X(:,7)))) rad2deg(max(abs(R.X(:,8)))) rad2deg(max(tilt)) ...
              max(abs(R.load(:,1)-m_nom*g)) max(max(abs(R.X(:,10:12))))];
end
farT=array2table(far,'RowNames',runs,'VariableNames',...
    {'MaxRoll_deg','MaxPitch_deg','MaxTilt_deg','MaxThrustDeviation_N','MaxBodyRate_rad_s'});
disp(farT)
writetable(linPred,fullfile('results','local_linear_prediction.csv'));
writetable(fixedK,fullfile('results','local_fixedK_heading.csv'));
writetable(farT,fullfile('results','local_distance_from_hover.csv'),'WriteRowNames',true);
