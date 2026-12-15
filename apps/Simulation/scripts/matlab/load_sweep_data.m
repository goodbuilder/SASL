function [T, meta] = load_sweep_data(dataset, root)
% Decode a single exported result dataset as a MATLAB table.
% Examples: T=load_sweep_data('evaluation_metrics');
%           S=load_sweep_data('main_summary');
% World positions / error axes: ENU [east,north,up], m. Missing numeric=NaN.
if nargin < 2, root = fileparts(mfilename('fullpath')); end
S = load(fullfile(root, 'data', [char(dataset) '.mat']));
names = reshape(cellstr(string(S.meta.column_order(:))), 1, []);
cols = cell(1, numel(names));
for k = 1:numel(names)
    name = names{k}; v = S.data.(name);
    if isfield(S.dictionary, name)
        dictionary = string(S.dictionary.(name)(:));
        v = dictionary(double(v(:)));
    end
    cols{k} = v(:);
end
T = table(cols{:}, 'VariableNames', names);
meta = S.meta;
end
