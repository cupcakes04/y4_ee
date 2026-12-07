%% Practical 5 Section 6: matched PD vs SF comparison (same plant, path, ICs, step, logging).
pairs = {'case1_nominal','case2_nominal','case3_nominal','case1_payload','case1_drag'};
metrics = {'PositionRMSE_m','MaxPositionError_m','YawRMSE_rad','PeakActualSpeed_rad_s','CommandAtLimit_percent'};
rows = {}; dev = zeros(numel(pairs),4); phaseRows = {};
for i = 1:numel(pairs)
    P = load(fullfile('results',['PD_' pairs{i}],'run.mat'),'result','summary');
    S = load(fullfile('results',['SF_' pairs{i}],'run.mat'),'result','summary');
    assert(isequal(P.result.t,S.result.t),'Time grids differ for %s.',pairs{i});
    for j = 1:height(P.summary)
        for k = 1:numel(metrics)
            pd = P.summary.(metrics{k})(j); sf = S.summary.(metrics{k})(j);
            r = {pairs{i}, P.summary.Phase{j}, metrics{k}, pd, sf, sf-pd};
            if j==1, rows(end+1,:) = r; else, phaseRows(end+1,:) = r; end %#ok<SAGROW>
        end
    end
    % Samplewise differences on the shared 0.02 s grid
    dev(i,:) = [max(vecnorm(S.result.X(:,1:3)-P.result.X(:,1:3),2,2)), ...
                max(abs(S.result.X(:)-P.result.X(:))), ...
                max(abs(S.result.load(:)-P.result.load(:))), ...
                max(abs(S.result.omega(:)-P.result.omega(:)))];
end
vn = {'Run','Phase','Metric','PD','SF','SF_minus_PD'};
cmp = cell2table(rows,'VariableNames',vn);
cmpB = cell2table(phaseRows,'VariableNames',vn);
devT = array2table(dev,'VariableNames',{'MaxPositionDiff_m','MaxAnyStateDiff','MaxLoadDiff_N_or_Nm','MaxRotorSpeedDiff_rad_s'},...
    'RowNames',pairs);
disp(cmp); disp(cmpB); disp(devT);
writetable(cmp, fullfile('results','comparison_pd_sf.csv'));
writetable(cmpB,fullfile('results','comparison_pd_sf_caseB_phases.csv'));
writetable(devT,fullfile('results','comparison_pd_sf_samplewise.csv'),'WriteRowNames',true);
