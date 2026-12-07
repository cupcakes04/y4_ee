%% Practical 5 Section 6 small-command checks, done on a TEMPORARY copy.
% The copy feeds the controller and ref_log from an 11-element Constant
% (rTest) instead of the path generator. Practical5_StateFeedback.slx is not changed.
practical4_setup
practical5_linearise
tmp='p5_check_tmp';
load_system('Practical5_StateFeedback');
save_system('Practical5_StateFeedback',tmp); close_system('Practical5_StateFeedback',0);
load_system(tmp);
ref=[tmp '/Reference'];
ph=get_param(ref,'PortHandles');
for k=1:2, delete_line(get_param(ph.Inport(k),'Line')); end   % Clock, caseId
delete_block([tmp '/caseId']); delete_block([tmp '/Clock']);
bd=sfroot().find('-isa','Simulink.BlockDiagram','Name',tmp);
ch=bd.find('-isa','Stateflow.EMChart','Path',ref);
ch.Script=sprintf(['function [r, pRef, vRef, aRef, yawRef, yawRateRef] = Reference(rc)\n' ...
 'r=rc; pRef=r(1:3); vRef=r(4:6); aRef=r(7:9); yawRef=r(10); yawRateRef=r(11);\nend\n']);
add_block('simulink/Sources/Constant',[tmp '/rTest'],'Value','rTest','Position',[-300 -400 -240 -370]);
add_line(tmp,'rTest/1','Reference/1','autorouting','smart');
set_param(tmp,'SolverType','Fixed-step','Solver','ode4','FixedStep','0.005',...
 'StopTime','10','ReturnWorkspaceOutputs','on');
Omega0=ones(4,1)*sqrt(m_nom*g/(4*kT));

cases={'1 small climb',     [0;0;-0.2;zeros(8,1)], 0
       '2 North, yaw 0',    [0.2;zeros(10,1)],     0
       '3 North, yaw pi/2', [0.2;zeros(8,1);pi/2;0], pi/2};
checks=table('Size',[3 7],'VariableTypes',[{'string'} repmat({'double'},1,6)],...
 'VariableNames',{'Check','N_end_m','E_end_m','D_end_m','phiDes0_rad','thetaDes0_rad','yaw_end_rad'});
for i=1:3
 rTest=cases{i,2}; X0=zeros(12,1); X0(9)=cases{i,3};
 out=sim(tmp);
 X=squeeze(out.X_log.Data); if size(X,1)~=12, X=X.'; end
 at=squeeze(out.att_log.Data); if size(at,1)~=3, at=at.'; end
 checks(i,:)={cases{i,1},X(1,end),X(2,end),X(3,end),at(1,1),at(2,1),X(9,end)};
end
disp(checks)
close_system(tmp,0); delete([tmp '.slx']); if isfile([tmp '.slxc']), delete([tmp '.slxc']); end
if ~exist('results','dir'),mkdir('results');end
writetable(checks,fullfile('results','small_command_checks.csv'));
