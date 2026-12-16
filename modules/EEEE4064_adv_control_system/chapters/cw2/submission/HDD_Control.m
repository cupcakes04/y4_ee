% Nicholas Khor 20617556

% Here there is my honest heads up:

% There is 2 html files that i work along side the ai:
% 1. guide.html: this is where i study the CW and bring in lecture concepts, so i can actively plan/decide designs
% 2. execution.html: this is my tech specifications where i request Ai for execution code and methodology and learn along

% Notes:
% a. I designed execution.html as a step by step guide lah, you can read it if u want.
% b. I dont understand (still) reduced observers, but the trade offs is real and the observer block is highly modular anyway

%% 01  HDD seek requirements
% Run with HDD_Seek.slx in the same folder. Both models start at rest.

clearvars
close all

seek  = 0.010;    % Target displacement (m)
Vlim  = 12;       % Symmetric voltage limit (V)
OSmax = 4;        % Maximum overshoot (%)
TsMax = 45e-3;    % Settling deadline (s)
tol   = 0.02;     % Settling band relative to the target

% MATLAB and Simulink log on the same time grid.
dt         = 20e-6;
duration_s = 0.12;
t          = (0:dt:duration_s)';


%% 02  Continuous plant and measured output
% State order is motor position, head position, motor speed, head speed.

A = [     0       0       1      0
          0       0       0      1
     -12500   12500  -512.5      0
        5e5    -5e5       0   -205 ];

B = [0; 0; 60; 0];
C = [0 1 0 0];           % Only head position is measured

P = ss(A, B, C, 0);

assert(rank(ctrb(A, B)) == 4, 'The plant must be controllable.')
assert(rank(obsv(A, C)) == 4, 'The plant must be observable.')


%% 03  Select the regulator and observer poles
% Start with the second-order estimates for overshoot and settling time.

logOS    = log(OSmax / 100);
zetaMin  = -logOS / hypot(pi, logOS);
sigmaMin = -log(tol) / TsMax;

% Add decay margin and round up to the next 10 per second.
sigma = ceil(1.14 * sigmaMin / 10) * 10;
zeta  = max(zetaMin, 1 / sqrt(1 + 0.70^2));
wd    = sigma * sqrt(1 - zeta^2) / zeta;

% Keep the second pair close to the flexible mode to limit drive demand.
seekPair = -sigma + [1i -1i] * wd;
flexPair = -1.1 * sigma + [1i -1i] * 695;
p        = [seekPair, flexPair];

qFull = -sigma * [3 4.4 5.5 6.5];
qRed  = -sigma * [5 7 9];


%% 04  Build the five controllers
% A and C use feedback, with u = sat(Nr - Gc y).
% B and D use the forward path, with u = sat(-Gc(y - r)).

labels = ["A Full FB"
          "B Full FW"
          "C Reduced FB"
          "D Reduced FW"
          "E Digital FB"];

pathType = ["feedback", "forward", "feedback", "forward", "feedback"];
nDesigns    = numel(labels);

% Each continuous pair shares a compensator. Only the reference path changes.
design(1) = makeController(P, p, qFull, "full");
design(2) = design(1);

design(3) = makeController(P, p, qRed, "reduced");
design(4) = design(3);

% E uses C's pole targets, mapped to the z-plane at 0.5 ms intervals.
sample_s = 25 * dt;
Pd       = c2d(P, sample_s, 'zoh');
pDigital = exp(p * sample_s);
qDigital = exp(qRed * sample_s);

design(5) = makeController(Pd, pDigital, qDigital, "reduced");

disp('Continuous feedback gain K')
disp(design(1).K)

disp('Full observer gain L')
disp(design(1).L)

disp('Reduced observer gain L')
disp(design(3).L)

disp('Digital feedback gain K')
disp(design(5).K)


%% 05  Simulate the voltage-limited seek in MATLAB
% Each trace contains head position, applied voltage and requested voltage.

M   = cell(1, nDesigns);
mat = zeros(nDesigns, 4);

for j = 1:nDesigns
    M{j} = integrateSeek(P, design(j), pathType(j), seek, Vlim, t);
    mat(j, :) = measure(M{j}, t, seek, tol);
end


%% 06  Repeat the seek in Simulink
% E uses exact held-input propagation in MATLAB and ode4 in Simulink.
% Small numerical differences are expected even with identical sample times.

result = sim('HDD_Seek');
assert(max(abs(result.tout - t)) < 1e-10, 'Time grids differ.')

S     = cell(1, nDesigns);
sl    = zeros(nDesigns, 4);
delta = zeros(nDesigns, 3);

for j = 1:nDesigns
    S{j} = result.get(sprintf('run%d', j));
    sl(j, :) = measure(S{j}, t, seek, tol);

    delta(j, :) = max(abs(M{j} - S{j}), [], 1);
end

disp('Maximum absolute differences between MATLAB and Simulink')
disp(table(labels, delta(:, 1), delta(:, 2), delta(:, 3), ...
    'VariableNames', {'Design', 'Head_m', 'Applied_V', 'Demand_V'}))


%% 07  Evaluate tracking and sensor noise with the limiter inactive
% Keep the frequency grid below the digital controller's Nyquist frequency.

wMax = min(4000, 0.95 * pi / sample_s);
w    = logspace(0, log10(wMax), 2000);

BW       = zeros(nDesigns, 1);
noise3k  = zeros(nDesigns, 1);
mag      = zeros(nDesigns, numel(w));
phaseDeg = zeros(size(mag));
noise    = zeros(size(mag));

for j = 1:nDesigns
    d = design(j);

    plant = P;
    if d.T > 0
        plant = Pd;
    end

    Gc = ss(d.F, d.G, d.H, d.D, plant.Ts);

    % Tracking from target position to head position.
    if pathType(j) == "forward"
        T = feedback(plant * Gc, 1);
    else
        T = d.N * feedback(plant, Gc);
    end

    assert(isstable(T) && abs(dcgain(T) - 1) < 1e-5)

    response = reshape(freqresp(T, w), 1, []);

    BW(j)          = bandwidth(T);
    mag(j, :)      = 20 * log10(abs(response));
    phaseDeg(j, :) = unwrap(angle(response)) * 180 / pi;

    % Sensor noise to drive voltage, expressed in mV per micrometre.
    % Changing the reference path leaves this channel unchanged.
    Un = -feedback(Gc, plant);

    noise(j, :) = abs(reshape(freqresp(Un, w), 1, [])) * 1e-3;
    noise3k(j)  = abs(freqresp(Un, 3000)) * 1e-3;
end


%% 08  Compare the designs and select the fastest passing seek
% Columns in mat and sl are settling time, overshoot, peak u and peak demand.

settlesOnTime = sl(:, 1) <= 1000 * TsMax;
withinOS      = sl(:, 2) <= OSmax;
withinVoltage = sl(:, 3) <= Vlim;

pass = settlesOnTime & withinOS & withinVoltage;

results = table(labels, ...
    mat(:, 1), sl(:, 1), ...
    mat(:, 2), sl(:, 2), ...
    mat(:, 3), sl(:, 3), mat(:, 4), sl(:, 4), ...
    BW, noise3k, pass, ...
    'VariableNames', {'Design', 'M_ms', 'SL_ms', 'M_OSpct', 'SL_OSpct', ...
                      'M_V', 'SL_V', 'M_Demand_V', 'SL_Demand_V', ...
                      'BW_rad_s', 'Noise_mV_um', 'Pass'});

% Split the wide table so the columns fit in the Command Window.
disp('Seek comparison     M = MATLAB     SL = Simulink')
disp(results(:, {'Design', 'M_ms', 'SL_ms', 'M_OSpct', 'SL_OSpct', 'Pass'}))

disp('Peak absolute voltage     Applied after limiting, demand before limiting')
disp(results(:, {'Design', 'M_V', 'SL_V', 'M_Demand_V', 'SL_Demand_V'}))

disp('Tracking bandwidth and sensor noise gain at 3000 rad/s')
disp(results(:, {'Design', 'BW_rad_s', 'Noise_mV_um'}))

% At the default settings C settles fastest and retains over 5 V of margin.
% B uses the least voltage and has the smallest overshoot.

times = sl(:, 1);
times(~pass) = Inf;

if any(pass)
    [bestTime, fastest] = min(times);
    fprintf('Fastest passing Simulink seek = %s, %.2f ms\n', ...
        labels(fastest), bestTime)
else
    warning('No design met every requirement. Retune before selecting one.')
end


%% 09  Test how observer speed affects the initial voltage
% A to D differ in both observer order and pole locations.
% Here we keep D's forward path fixed and vary only its observer poles.

rates = [3 5 8];
sensitivity = zeros(numel(rates), 6);

for j = 1:numel(rates)
    decay = sigma * rates(j);
    qTest = -decay * [1 1.4 1.8];

    d = makeController(P, p, qTest, "reduced");
    trial = integrateSeek(P, d, "forward", seek, Vlim, t);

    initialDemand = trial(1, 3);
    sensitivity(j, :) = [decay, initialDemand, measure(trial, t, seek, tol)];
end

% At 800 per second the initial request reaches -18.52 V and clips to -12 V.
disp('Reduced forward controller')
disp(array2table(sensitivity, 'VariableNames', ...
    {'Decay_per_s', 'Initial_V', 'Settle_ms', 'OS_pct', 'Applied_V', 'Demand_V'}))


%% 10  Test how sampling affects the digital seek
% Recompute the digital gains for each period. Assume zero computation delay.

intervals = dt * [10 25 50 100];
sampled   = zeros(numel(intervals), 5);

for j = 1:numel(intervals)
    h = intervals(j);
    testPlant = c2d(P, h, 'zoh');

    d = makeController(testPlant, exp(p * h), exp(qRed * h), "reduced");
    trial = integrateSeek(P, d, "feedback", seek, Vlim, t);

    sampled(j, :) = [h * 1000, measure(trial, t, seek, tol)];
end

% At 0.5 ms, E settles just 0.06 ms later than C.
% Its higher sensor noise gain at 3000 rad/s is the main trade-off here.
disp('Digital feedback controller')
disp(array2table(sampled, 'VariableNames', ...
    {'Period_ms', 'Settle_ms', 'OS_pct', 'Applied_V', 'Demand_V'}))


%% 11  Plot MATLAB lines against Simulink samples
colors = [0.00  0.34  0.57
          0.80  0.33  0.05
          0.00  0.50  0.33
          0.59  0.24  0.64
          0.33  0.34  0.39];

time_ms   = 1000 * t;
target_mm = 1000 * seek;
band_mm   = target_mm * [1 - tol, 1 + tol];
deadline  = 1000 * TsMax;
markers   = 1:100:numel(t);

figure('Name', 'Limited seek | implementation checks', ...
    'Position', [50 40 1100 920])
tiledlayout(nDesigns, 2, 'TileSpacing', 'compact')

for j = 1:nDesigns
    % Left column shows the head position in millimetres.
    nexttile
    plot(time_ms, 1000 * M{j}(:, 1), 'Color', colors(j, :), 'LineWidth', 1.6)
    hold on
    plot(time_ms(markers), 1000 * S{j}(markers, 1), 'ko', 'MarkerSize', 3)

    yline(band_mm, ':')
    xline(deadline, '--')
    ylabel(labels(j))
    xlim([0 75])
    grid on

    if j == 1
        title('Head (mm) | line MATLAB, circles Simulink')
    end
    if j == nDesigns
        xlabel('Time (ms)')
    end

    % Right column shows the voltage after saturation.
    nexttile
    plot(time_ms, M{j}(:, 2), 'Color', colors(j, :), 'LineWidth', 1.6)
    hold on
    plot(time_ms(markers), S{j}(markers, 2), 'ko', 'MarkerSize', 3)

    yline([-Vlim Vlim], 'r:')
    ylim(1.1 * [-Vlim Vlim])
    xlim([0 75])
    grid on

    if j == 1
        title('Applied voltage (V) | red limits')
    end
    if j == nDesigns
        xlabel('Time (ms)')
    end
end


%% 12  Inspect the final crossing of the settling band
figure('Name', 'Which response stays inside the band?')
hold on

for j = 1:nDesigns
    plot(time_ms, 1000 * S{j}(:, 1), 'Color', colors(j, :), 'LineWidth', 1.4)
end

legend(labels, 'Location', 'southeast', 'AutoUpdate', 'off')

yline(band_mm, 'k--')
yline(target_mm * (1 + OSmax / 100), 'r:')
xline(deadline, 'k:')

xlim([15 65])
ylim(target_mm * [0.94 1.05])
xlabel('Time (ms)')
ylabel('Head position (mm)')
grid on


%% 13  Plot the linear frequency responses
% E represents the response at sampling instants.

figure('Name', 'Tracking and sensor noise', 'Position', [60 45 950 820])
tiledlayout(3, 1)

nexttile
plotResponses(w, mag, colors, 1:nDesigns)
ylabel('Head / target (dB)')
legend(labels, 'Location', 'southwest', 'AutoUpdate', 'off')
yline(-3, 'k:')

nexttile
plotResponses(w, phaseDeg, colors, 1:nDesigns)
ylabel('Phase (deg)')

% A and B share one noise curve. C and D share another.
nexttile
plotResponses(w, noise, colors, [1 3 5])
ylabel('Voltage / noise (mV/um)')
legend('A and B', 'C and D', 'E', 'Location', 'best')
xlabel('Angular frequency (rad/s)')


%% Local functions

function d = makeController(P, p, q, observerType)
    % MAKECONTROLLER  Place the poles and build the observer compensator.
    %   n is the observer order. Use 4 for "full" and 3 for "reduced".
    %
    %   Inputs
    %     P             1x1 ss       Four-state HDD with one input and output
    %     p             1x4 double   Regulator poles in the plant's s or z plane
    %     q             1xn double   Observer poles in the same plane
    %     observerType  1x1 string   "full" estimates all states
    %                                "reduced" uses measured head position
    %
    %   Returns
    %     d             1x1 struct   Controller used by MATLAB and Simulink
    %       F           nxn double   Controller state matrix
    %       G           nx1 double   Controller input matrix
    %       H           1xn double   Controller output matrix
    %       D           1x1 double   Direct feedthrough gain (V/m)
    %       N           1x1 double   Reference gain for feedback (V/m)
    %       K           1x4 double   State feedback gain
    %       L           nx1 double   Observer gain
    %       T           1x1 double   Sample period (s), zero for continuous

    arguments
        P
        p
        q
        observerType (1,1) string {mustBeMember(observerType, ["full", "reduced"])}
    end

    [A, B, C, ~] = ssdata(P);
    K = place(A, B, p);

    if observerType == "reduced"
        % The measured state is x2. Estimate the remaining three states.
        % Store z = b_hat - L*y to avoid differentiating the measurement.
        i = [1 3 4];
        L = place(A(i, i)', A(2, i)', q)';

        Fo = A(i, i) - L * A(2, i);
        Go = A(i, 2) - L * A(2, 2) + Fo * L;
        J  = B(i) - L * B(2);       % B(2) can be nonzero after ZOH

        H = K(i);
        D = K(2) + H * L;           % Direct measurement feedthrough
    else
        % The full observer estimates all four states.
        L = place(A', C', q)';

        Fo = A - L * C;
        Go = L;
        J  = B;

        H = K;
        D = 0;
    end

    % Feed the compensator output back into the observer with negative sign.
    F = Fo - J * H;
    G = Go - J * D;

    % The plant integrator makes this gain sufficient for unit DC tracking.
    N = dcgain(ss(F, G, H, D, P.Ts));

    d = struct('F', F, 'G', G, 'H', H, 'D', D, ...
               'N', N, 'K', K, 'L', L, 'T', P.Ts);
end


function out = integrateSeek(P, d, pathType, r, limit, t)
    % INTEGRATESEEK  Simulate a voltage-limited seek from rest.
    %
    %   Inputs
    %     P        1x1 ss        Continuous four-state HDD plant
    %     d        1x1 struct    Controller returned by makeController
    %     pathType 1x1 string    "forward" or "feedback" reference path
    %     r        1x1 double    Target displacement (m)
    %     limit    1x1 double    Maximum absolute motor voltage (V)
    %     t        Nx1 double    N equally spaced times from zero (s)
    %
    %   Returns
    %     out      Nx3 double    One row per time in t
    %       (:,1)  Head position (m)
    %       (:,2)  Applied voltage after saturation (V)
    %       (:,3)  Requested voltage before saturation (V)

    arguments
        P
        d
        pathType (1,1) string {mustBeMember(pathType, ["forward", "feedback"])}
        r
        limit
        t
    end

    [A, B, C, ~] = ssdata(P);
    h = t(2) - t(1);

    x = zeros(4, 1);
    z = zeros(size(d.F, 1), 1);
    out = zeros(numel(t), 3);

    % Only the feedback path adds Nr directly at the plant input.
    if pathType == "feedback"
        feed = d.N * r;
        referenceOffset = 0;
    else
        feed = 0;
        referenceOffset = r;
    end
    saturate = @(cmd) max(-limit, min(limit, cmd));

    if d.T > 0
        % Digital controller with a continuous plant under held voltage.
        stride = round(d.T / h);
        assert(stride >= 1 && abs(stride * h - d.T) < 1e-12)

        Ph = c2d(P, h, 'zoh');
        Ah = Ph.A;
        Bh = Ph.B;

        for k = 1:numel(t)
            % Update the control voltage only at the sampling instants.
            if mod(k - 1, stride) == 0
                measurement = C * x - referenceOffset;
                cmd = feed - d.H * z - d.D * measurement;
                u = saturate(cmd);

                z = d.F * z + d.G * measurement;
            end

            out(k, :) = [C * x, u, cmd];
            x = Ah * x + Bh * u;
        end

    else
        % Continuous controller. Stack the plant and observer states.
        state = [x; z];

        dynamics = [A,       zeros(4, numel(z))
                    d.G * C, d.F];

        drive  = [B; zeros(size(z))];
        offset = [zeros(4, 1); -d.G * referenceOffset];

        gain = [d.D * C, d.H];
        bias = feed + d.D * referenceOffset;

        % Apply the voltage limit at each intermediate RK4 evaluation.
        rhs = @(v) dynamics * v + offset + drive * saturate(bias - gain * v);

        for k = 1:numel(t)
            cmd = bias - gain * state;
            out(k, :) = [state(2), saturate(cmd), cmd];

            k1 = rhs(state);
            k2 = rhs(state + h * k1 / 2);
            k3 = rhs(state + h * k2 / 2);
            k4 = rhs(state + h * k3);

            state = state + h * (k1 + 2*k2 + 2*k3 + k4) / 6;
        end
    end
end


function m = measure(data, t, r, tol)
    % MEASURE  Calculate seek performance relative to the target.
    %
    %   Inputs
    %     data  Nx3 double   Head position (m), applied V, requested V
    %     t     Nx1 double   Time of each of the N samples (s)
    %     r     1x1 double   Nonzero target displacement (m)
    %     tol   1x1 double   Fractional settling tolerance, e.g. 0.02
    %
    %   Returns
    %     m     1x4 double   Metrics for one controller
    %       (1) Settling time (ms), Inf if still outside at the last sample
    %       (2) Overshoot relative to the target (%)
    %       (3) Peak absolute applied voltage (V)
    %       (4) Peak absolute requested voltage (V)

    % Settling begins one sample after the last excursion outside the band.
    head = data(:, 1);
    lastOutside = find(abs(head - r) > tol * abs(r), 1, 'last');

    if isempty(lastOutside)
        ts = 0;
    elseif lastOutside == numel(t)
        ts = Inf;
    else
        ts = t(lastOutside + 1);
    end

    overshoot   = 100 * max(0, max(head / r) - 1);
    peakApplied = max(abs(data(:, 2)));
    peakDemand  = max(abs(data(:, 3)));

    m = [1000 * ts, overshoot, peakApplied, peakDemand];
end


function plotResponses(w, values, colors, rows)
    % PLOTRESPONSES  Plot selected designs on a logarithmic frequency axis.
    %
    %   Inputs
    %     w       1xF double   F angular frequencies (rad/s)
    %     values  DxF double   One response per design, D designs in total
    %     colors  Dx3 double   RGB triplet per design, scaled from 0 to 1
    %     rows    1xR double   Indices of the R designs to plot, in order
    %
    %   Returns
    %     No output. Draws on the current axes and leaves hold on.

    for j = rows
        semilogx(w, values(j, :), 'Color', colors(j, :), 'LineWidth', 1.5)
        hold on
    end

    grid on
end
