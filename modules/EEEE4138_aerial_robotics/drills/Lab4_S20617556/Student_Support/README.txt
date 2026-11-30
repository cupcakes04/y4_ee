EEEE4138 AERIAL ROBOTICS
Student support for Practicals 4 and 5 
Use these files with the revised student guides. No completed controller or
coursework reference generator is supplied. Retain your own allocated parameters.

PRACTICAL 4
1 Extract this folder. Copy its .m files beside your Practical 3 scripts.
2 In MATLAB select that folder as Current Folder. Save a copy of your model as
  Practical4_Tracking.slx. Retain your Practical 3 original.
3 Complete practical4_reference.m following Sections 2 and 3 of the guide.
  Its initial error message is intentional. Remove it after implementing the function.
4 Run check_practical4_reference, then plot_practical4_reference(1).
  Repeat the plot command with 2 and 3 and inspect all paths.
5 Make the model and logging changes in Sections 4-6 of the guide.
6 Edit caseId, scenario, solverStep and runTag in practical4_run.m. Save the script.
7 Type practical4_run in the Command Window.
8 Open the folder printed by the runner, for example results/PD_case1_nominal.

PRACTICAL 5
1 Copy your COMPLETED Practical 4 folder to Practical5_Sxx. Retain the PD results.
2 Save the copied model as Practical5_StateFeedback.slx.
3 Complete the supplied practical5_linearise.m template using Sections 1-4.
  Its error message is intentional. Do not change the assigned aircraft parameters.
4 To check the design alone, type practical4_setup, then practical5_linearise.
5 Implement the derived gains in the SF model. Follow Section 5 for heading handling.
6 Edit the options in practical5_run.m, save it, then type practical5_run.
  This runner loads parameters, calculates the design, applies the scenario,
  sets initial conditions, loads the model, simulates and saves results.
7 Open results/SF_case1_nominal (or the printed folder for the selected run).
  Motor lag is disabled in all Task 3 baseline runs.

RESULTS
run.mat: simulation output, processed result and metrics table.
summary.csv: overall metrics, plus the four phases for Case B.
tracking_plots.png and path.png: time histories and 3D path.
settings.mat: parameters, gains, initial conditions and solver step.
Practical 5 also saves state_feedback_design.mat for each run.
The runners stop before replacing an existing run.mat. Change runTag, or set
overwriteExisting=true if you intend to replace that particular run.
For the motor convergence test use solverStep=.0025 and runTag='fine'.

Use base-workspace variables as in Practical 3. Model callbacks or model-workspace
values must not override the scenario selected by the runner. Opening a model
alone does not produce the saved results.
