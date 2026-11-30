% STUDENT TASK: complete this script using Practical 5 Sections 1-4.
% practical5_run calls practical4_setup before this script.
% For a separate design check, run practical4_setup first.
% Do not call clear, change the aircraft parameters or overwrite allocation A.
Jx=Jdiag(1);Jy=Jdiag(2);Jz=Jdiag(3);
% Create Ahover (12x12), Bhover (12x4), Chover (4x12), Dhover (4x4).
% Construct Co, Ob; calculate sc, so, tolC, tolO, rankC and rankO.
% Calculate kXY,dXY,kD,dD,kA,dA, assemble K, then closedLoopPoles.
error('Complete practical5_linearise.m from Sections 1-4, then remove this error line.');
% After deriving and checking the design, add:
% if ~exist('results','dir'),mkdir('results');end
% save(fullfile('results','hover_design.mat'),'Ahover','Bhover','Chover',...
%  'Dhover','K','sc','so','tolC','tolO','rankC','rankO','closedLoopPoles',...
%  'kXY','dXY','kD','dD','kA','dA');
