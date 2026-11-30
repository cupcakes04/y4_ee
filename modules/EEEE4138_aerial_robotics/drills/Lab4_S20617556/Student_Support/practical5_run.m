% Edit the options BELOW setup, save, then run this script in the Command Window.
practical4_setup
practical5_linearise

caseId=1;                  % 1=A, 2=B, 3=C
scenario='nominal';         % Allowed: nominal, payload, drag
solverStep=.005;            % Use .0025 for the Practical 4 convergence run
runTag='';                 % For example 'fine' or 'retuned'; no spaces
overwriteExisting=false;   % Set true only to replace this named run
model='Practical5_StateFeedback';
designLabel='SF';

assert(isscalar(caseId) && ismember(caseId,1:3),'caseId must be 1, 2 or 3.');
assert(any(strcmp(scenario,{'nominal','payload','drag'})),'Unsupported scenario for this practical.');
assert(isscalar(solverStep) && isfinite(solverStep) && solverStep>0 ...
 && abs(.02/solverStep-round(.02/solverStep))<1e-9,...
 'The solver step must divide the 0.02 s logging interval.');
assert(isempty(runTag) || ~isempty(regexp(runTag,'^[A-Za-z0-9_-]+$','once')),...
 'Use only letters, numbers, hyphens and underscores in runTag.');
% Only the plant mass changes in the payload test.
switch scenario
 case 'payload', m=1.80*m0;
 case 'drag', c_drag=.25;
 case 'motor', lagEnabled=1;
end
assert(lagEnabled==0,'Task 3 baseline tests must have motor lag disabled.');

r0=practical4_reference(0,caseId);
assert(isequal(size(r0),[11 1]) && all(isfinite(r0)),'Reference must be a finite 11-by-1 vector.');
X0=zeros(12,1);X0(1:3)=r0(1:3);X0(9)=r0(10);
Omega0=ones(4,1)*sqrt(m_nom*g/(4*kT));
durations=[190 790 190];
label=sprintf('%s_case%d_%s',designLabel,caseId,scenario);
if ~isempty(runTag),label=[label '_' runTag];end
folder=fullfile('results',label);
assert(overwriteExisting || ~exist(fullfile(folder,'run.mat'),'file'),...
 'Results already exist in %s. Choose another runTag or allow replacement.',folder);
assert(isfile([model '.slx']),'Save %s.slx in the Current Folder first.',model);
load_system(model);
set_param(model,'SolverType','Fixed-step','Solver','ode4',...
 'FixedStep',num2str(solverStep,16),'StopTime',num2str(durations(caseId)),...
 'ReturnWorkspaceOutputs','on');
out=sim(model);
summary=save_practical45(out,folder,Omega_max,caseId);
save(fullfile(folder,'settings.mat'),'m','m_nom','m0','l','g','Jdiag',...
 'kT','kM','Omega_max','X0','Omega0','caseId','scenario','tau_m','lagEnabled',...
 'wnXY','wnD','wnAtt','zeta','tiltMax','solverStep','runTag','model','designLabel');

save(fullfile(folder,'state_feedback_design.mat'),'Ahover','Bhover','Chover',...
 'Dhover','K','sc','so','tolC','tolO','rankC','rankO','closedLoopPoles',...
 'kXY','dXY','kD','dD','kA','dA');
