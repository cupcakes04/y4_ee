%% Runs all 7 Practical 4 / CW Task 2 simulations through the SUPPLIED runner.
% For each run it copies practical4_run.m, edits only the option lines
% (caseId, scenario, solverStep, runTag), and runs the copy. The runner logic
% itself is unchanged. Existing results folders are skipped, not overwritten.
runs = { % caseId  scenario   solverStep  runTag
    1, 'nominal', .005,  ''
    2, 'nominal', .005,  ''
    3, 'nominal', .005,  ''
    1, 'payload', .005,  ''
    1, 'drag',    .005,  ''
    1, 'motor',   .005,  ''
    1, 'motor',   .0025, 'fine'
};
src = fileread('practical4_run.m');
tmp = 'p4run_tmp.m';   % must sit in this folder so the setup scripts are on the path
for k = 1:size(runs,1)
    [c, sc, h, tag] = runs{k,:};
    label = sprintf('PD_case%d_%s', c, sc); if ~isempty(tag), label = [label '_' tag]; end
    if isfile(fullfile('results', label, 'run.mat'))
        fprintf('Skip %s (already exists)\n', label); continue
    end
    s = regexprep(src, 'caseId=\d;',              sprintf('caseId=%d;', c), 'once');
    s = regexprep(s,   'scenario=''\w*'';',        sprintf('scenario=''%s'';', sc), 'once');
    s = regexprep(s,   'solverStep=[\d.]+;',       sprintf('solverStep=%g;', h), 'once');
    s = regexprep(s,   'runTag='''';',             sprintf('runTag=''%s'';', tag), 'once');
    fid = fopen(tmp, 'w'); fwrite(fid, s); fclose(fid);
    fprintf('\n===== %s =====\n', label); tic
    clear p4run_tmp; p4run_tmp; toc    % clear forces MATLAB to re-read the edited file
end
delete(tmp);
