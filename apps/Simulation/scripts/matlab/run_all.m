% Run from the exported package, with data/ beside this file.
% Generates PNG, PDF, FIG and aggregation CSVs in figures/.
root = fileparts(mfilename('fullpath'));
addpath(root);
plot_sweep_results(fullfile(root, 'figures'));
