function summary=save_practical45(out,folder,Omega_max,caseId)
% Validate the seven logs before calculating coursework metrics.
assert(isscalar(Omega_max) && isfinite(Omega_max) && Omega_max>0);
assert(isscalar(caseId) && ismember(caseId,1:3));
fields={'X','ref','att','load','cmd','omega','raw'};
names={'X_log','ref_log','att_log','load_log','Omega_cmd_log','Omega_log','raw_log'};
widths=[12 11 3 4 4 4 4];
for k=1:numel(fields)
 try
 ts=out.get(names{k});
 catch,error('Missing log %s. Check the To Workspace variable name.',names{k});end
 assert(isa(ts,'timeseries'),'Set %s Save format to Timeseries.',names{k});
 t=ts.Time(:);
 if k==1
  result.t=t;
  assert(numel(t)>1 && all(isfinite(t)),'No usable time samples.');
 else
  assert(numel(t)==numel(result.t) && max(abs(t-result.t))<1e-9,...
   'Time grid for %s differs from X_log. Use 0.02 s for every log.',names{k});
 end
 if ts.IsTimeFirst,a=reshape(ts.Data,numel(t),[]);
 else,a=reshape(ts.Data,[],numel(t)).';end
 assert(size(a,2)==widths(k),'%s needs %d signal columns.',names{k},widths(k));
 assert(isreal(a) && all(isfinite(a(:))),'Non-finite or complex values in %s.',names{k});
 result.(fields{k})=a;
end
assert(max(abs(diff(result.t)-.02))<1e-8,'Use 0.02 s uniform logging.');
durations=[190 790 190];
assert(abs(result.t(1))<1e-9 && abs(result.t(end)-durations(caseId))<1e-7,...
 'The saved run must include t=0 and the complete final hold.');
result.P=zeros(30,1);result.P(8)=Omega_max;result.caseId=caseId;
result.limitTolerance=1e-6;result.folder=folder;
assert(all(result.cmd(:)>=-1e-6 & result.cmd(:)<=Omega_max+1e-6),...
 'Omega_cmd_log must contain speed commands AFTER clipping.');
if ~exist(folder,'dir'),mkdir(folder);end
summary=lab_metrics(result);
save(fullfile(folder,'run.mat'),'out','result','summary');
writetable(summary,fullfile(folder,'summary.csv'));
lab_plot(result);
fprintf('Saved MAT, CSV and plots in %s\n',folder);disp(summary);
end
