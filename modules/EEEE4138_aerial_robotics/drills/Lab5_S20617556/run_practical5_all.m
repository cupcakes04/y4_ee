%% Runs all 5 Practical 5 / CW Task 3 simulations through the SUPPLIED runner.
% Same method as run_practical4_all: copy practical5_run.m, edit only the
% option lines (caseId, scenario, runTag), run the copy. Existing results are skipped.
runs = { % caseId  scenario   runTag
    1, 'nominal', ''
    2, 'nominal', ''
    3, 'nominal', ''
    1, 'payload', ''
    1, 'drag',    ''
};
src = fileread('practical5_run.m');
tmp = 'p5run_tmp.m';
for k = 1:size(runs,1)
    [c, sc, tag] = runs{k,:};
    label = sprintf('SF_case%d_%s', c, sc); if ~isempty(tag), label = [label '_' tag]; end
    if isfile(fullfile('results', label, 'run.mat'))
        fprintf('Skip %s (already exists)\n', label); continue
    end
    s = regexprep(src, 'caseId=\d;',         sprintf('caseId=%d;', c), 'once');
    s = regexprep(s,   'scenario=''\w*'';',   sprintf('scenario=''%s'';', sc), 'once');
    s = regexprep(s,   'runTag='''';',        sprintf('runTag=''%s'';', tag), 'once');
    fid = fopen(tmp, 'w'); fwrite(fid, s); fclose(fid);
    fprintf('\n===== %s =====\n', label); tic
    clear p5run_tmp; p5run_tmp; toc
end
delete(tmp);
