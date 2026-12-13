function R2 = cw2_explore(studentID)
%CW2_EXPLORE  EEEE3116 Coursework 2 - your code-review experiment (Task 2).
%   Run AFTER cw2_main(studentID), from the folder that contains faces/ :
%       R2 = cw2_explore(20512345);
%   This file starts as an exact copy of the PCA in cw2_main.m (Steps 1-8).
%   cw_params(yourID) prints your experiment number C (1-4). Find the place in
%   Steps 1-8 below that your experiment is about and make that ONE change
%   (Task 2 of the brief says what each C means). Mark it with a comment
%       % CHANGED (C = ...): <what you changed>
%   then run this function. It compares your changed results with the supplied
%   ones in results_cw2.mat, prints Table 4 and saves table4_cw2.csv and
%   explore_cw2.mat. Submit this file with your change in it.
%   Do not change cw2_main.m itself.

    P = cw_params(studentID);
    if ~isfile('results_cw2.mat'), error('Run cw2_main(%d) first.', studentID); end
    S0 = load('results_cw2.mat', 'R');  R0 = S0.R;
    if R0.studentID ~= studentID, error('results_cw2.mat belongs to another ID.'); end

    train = {'N1','N2','N3','N4','N5','N6','E1','E2','E3','E4'};
    X0 = load_faces(train);                    % 16384 x 10 training photos
    n  = size(X0, 2);
    R2 = struct('studentID', studentID, 'T', P.cw2.T, 'change', P.cw2.change);

    % ===================== copy of cw2_main.m, Steps 1-8 =====================
    % Step 1: mean face and centred data  X = [x_1 - m, ..., x_10 - m]
    m = mean(X0, 2);
    X = X0 - m;

    % Step 2: the SMALL matrix L = X'X/(n-1) (10x10); eigenvalues largest first
    L = (X' * X) / (n - 1);
    [W, D] = eig((L + L') / 2);
    [lam, idx] = sort(diag(D), 'descend');
    W = W(:, idx);

    % Step 3: sign convention - each w_i has its largest-magnitude entry positive
    for i = 1:n
        [~, j] = max(abs(W(:, i)));
        if W(j, i) < 0, W(:, i) = -W(:, i); end
    end

    % Step 4: eigenfaces u_i = X*w_i / ||X*w_i||
    U = X * W(:, 1:n-1);
    U = U ./ sqrt(sum(U.^2, 1));

    % Step 5: eigenvalues, cumulative variance and k_T
    R2.lambda = lam';
    R2.cumvar = (cumsum(lam) / sum(lam))';
    R2.kT     = find(R2.cumvar >= P.cw2.T/100, 1);

    % Step 6: scores of the training photos on eigenfaces 1-3
    R2.scores = U(:, 1:3)' * X;

    % Step 7: held-out photos (mean removed), residual after projection onto U_k
    % CHANGED (C = 4): held-out photos NOT centred - the mean face m is no longer
    %                  subtracted from H1 and S2 (was: Y = load_faces({'H1', 'S2'}) - m;)
    Y = load_faces({'H1', 'S2'});
    R2.res_H1 = zeros(1, n-1);  R2.res_S2 = zeros(1, n-1);
    for k = 1:n-1
        Uk = U(:, 1:k);
        y = Y(:,1);  R2.res_H1(k) = norm(y - Uk*(Uk'*y)) / norm(y);
        y = Y(:,2);  R2.res_S2(k) = norm(y - Uk*(Uk'*y)) / norm(y);
    end

    % Step 8: recognition - nearest training photo in eigenface coordinates
    [R2.nn_H1,    R2.nn_S2]    = nearest(U(:, 1:R2.kT), X, Y);
    [R2.nn_H1_d3, R2.nn_S2_d3] = nearest(U(:, 4:n-1), X, Y);
    % ======================== end of the copied code ========================

    save('explore_cw2.mat', 'R2');
    table4(R0, R2, train);
end

function [a, b] = nearest(Uk, X, Y)
    Z = Uk' * X;  z = Uk' * Y;
    [~, a] = min(sum((Z - z(:,1)).^2, 1));
    [~, b] = min(sum((Z - z(:,2)).^2, 1));
end

function table4(R0, R2, train)
% Table 4: supplied results (cw2_main) next to your changed results (cw2_explore).
% Residuals are compared at k = k_T of the SUPPLIED code, so both use the same k.
    k = R0.kT;
    names = {'lambda_1', 'lambda_2', 'lambda_3', 'lambda_10', 'k_T', ...
             'score N1 on u_1', 'score N1 on u_2', 'score N1 on u_3', ...
             sprintf('residual H1 (k=%d)', k), sprintf('residual S2 (k=%d)', k), ...
             'nearest to H1 (1..k_T)', 'nearest to S2 (1..k_T)', ...
             'nearest to H1 (4..9)', 'nearest to S2 (4..9)'};
    v0 = values(R0, k, train);  v2 = values(R2, k, train);
    fid = fopen('table4_cw2.csv', 'w');
    fprintf(fid, 'quantity,supplied_cw2_main,changed_cw2_explore_C%d\n', R2.change);
    fprintf('\nTable 4 - code experiment C = %d\n', R2.change);
    fprintf('%-26s %14s %14s\n', 'quantity', 'supplied', 'changed');
    for i = 1:numel(names)
        fprintf('%-26s %14s %14s\n', names{i}, v0{i}, v2{i});
        fprintf(fid, '%s,%s,%s\n', names{i}, v0{i}, v2{i});
    end
    fclose(fid);
    if isequal(v0, v2)
        warning('cw2_explore:same', ['Your changed results are identical to the supplied ones. ' ...
                'Have you made your change (C = %d) and saved the file?'], R2.change);
    else
        fprintf('Saved table4_cw2.csv and explore_cw2.mat. Put Table 4 on your results page.\n');
    end
end

function v = values(R, k, train)
    g = @(x) sprintf('%.4g', x);
    v = {g(R.lambda(1)), g(R.lambda(2)), g(R.lambda(3)), g(R.lambda(end)), sprintf('%d', R.kT), ...
         g(R.scores(1,1)), g(R.scores(2,1)), g(R.scores(3,1)), g(R.res_H1(k)), g(R.res_S2(k)), ...
         train{R.nn_H1}, train{R.nn_S2}, train{R.nn_H1_d3}, train{R.nn_S2_d3}};
end
