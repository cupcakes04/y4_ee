% Run from the Command Window or the supplied run script.
% Keep your own Practical 2 parameters and Practical 3 setup in this folder.
practical3_setup
requiredNames={'m0','l','m_nom','g','kT','kM','Omega_max','Jdiag',...
 'wnXY','wnD','wnAtt','zeta','tiltMax'};
for ii=1:numel(requiredNames)
 assert(exist(requiredNames{ii},'var')==1,...
  'Missing setup variable %s. Check your Practical 2/3 scripts.',requiredNames{ii});
end
assert(abs(m_nom-1.5*m0)<1e-9,'Use nominal total mass 1.50*m0.');
assert(abs(Omega_max-800)<1e-9,'Restore the coursework speed limit of 800 rad/s.');
assert(numel(Jdiag)==3 && all(Jdiag(:)>0),'Jdiag must contain three positive inertias.');
mode=2; m=m_nom; c_drag=0;
tau_m=.020; lagEnabled=0;
% The runner sets the chosen path and initial conditions after this setup.
