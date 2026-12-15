function plot_sweep_results(outputDir)
% Source-backed plots. No Statistics toolbox; no estimator reruns.
% Numeric means below are available-finite-case means, not pooled frame RMSE.
% Error fields are ENU east/north/up metres. References are planned paths.
root = fileparts(mfilename('fullpath'));
if nargin < 1, outputDir = fullfile(root, 'figures'); end
if ~exist(outputDir, 'dir'), mkdir(outputDir); end
methods = ["A_rtk_independent", "B_rtk_joint", "C_no_drone_rtk_joint"];
variants = ["RPY_IMU", "YAW_ONLY"];
S = load_sweep_data('main_summary', root);

% 1. Archived reference geometry. No conversion to NED or optical coordinates.
R = load(fullfile(root, 'data', 'reference_paths.mat'));
fig = figure('Color','w','Name','Archived reference paths');
subplot(1,2,1); hold on;
paths = {'P0','P1','P2','P3','P4'};
for k=1:numel(paths)
    p=R.references.(paths{k}).position_world_enu_m;
    plot(p(:,1),p(:,2),'LineWidth',1.5,'DisplayName',paths{k});
end
xlabel('East (m)'); ylabel('North (m)'); title('Calibration reference: 400 to 300 m'); grid on; legend('Location','best');
subplot(1,2,2); hold on;
for k=1:numel(paths)
    p=R.references.(paths{k}).position_world_enu_m;
    plot3(p(:,1),p(:,2),p(:,3),'LineWidth',1.5,'DisplayName',paths{k});
end
view(35,25); xlabel('East (m)'); ylabel('North (m)'); zlabel('Up (m)'); grid on;
title('World ENU: planned references'); savePlot(fig,outputDir,'01_reference_paths');

% 2. Keep initial-yaw families and sample scopes separate.
for family=["existing_yaw","gps_yaw90"]
 for scope=["all_data","matched_200"]
    fig=figure('Color','w','Name',char(family+" "+scope)); hold on;
    for v=1:2
        values=nan(3,1);
        for m=1:3
            take=S.family==family & S.data_scope==scope & S.method==methods(m) & S.attitude_variant==variants(v);
            assert(nnz(take)==1,'Expected one summary row per method and variant.');
            values(m)=S.position_3d_rmse_mean_m(take);
        end
        semilogy((1:3)+(v-1.5)*.15,values,'o','MarkerSize',8,'LineWidth',1.5,'DisplayName',char(variants(v)));
    end
    set(gca,'YScale','log','XTick',1:3,'XTickLabel',{'A','B','C'}); xlim([.6,3.4]); grid on;
    ylabel('Mean of case 3D RMSE (m), logarithmic');
    title({char(family+" / "+scope),'All paths/conditions; not P2-only performance'},'Interpreter','none');
    legend('Location','best','Interpreter','none');
    savePlot(fig,outputDir,char("02_main_"+family+"_"+scope));
 end
end

% 3. Per-path nominal-Y0 comparison, existing yaw / G0 / all data.
E=load_sweep_data('evaluation_metrics',root);
pathSummary=table();
fig=figure('Color','w','Name','G0 path comparison');hold on;
for m=1:3
 for v=1:2
    values=nan(5,1);
    for k=1:5
        take=startsWith(E.calibration_run_id,"G0-"+string(paths{k})+"-") & E.yaw_case=="Y0" & E.data_scope=="all_data" & E.method==methods(m) & E.attitude_variant==variants(v);
        metric=E.position_3d_rmse_m(take); good=finiteMask(metric);
        values(k)=finiteMean(metric);
        row=table(methods(m),variants(v),string(paths{k}),nnz(take),nnz(good),values(k),...
            'VariableNames',{'method','variant','path','total_cases','finite_metric_cases','mean_case_rmse_m'});
        pathSummary=[pathSummary;row]; %#ok<AGROW>
    end
    semilogy(1:5,values,'-o','DisplayName',char(methods(m)+" / "+variants(v)));
 end
end
set(gca,'YScale','log','XTick',1:5,'XTickLabel',paths);grid on;
ylabel('Mean case 3D RMSE (m), logarithmic');title('G0 / Y0 / all data; MC and physical repeats aggregated');
legend('Location','best','Interpreter','none');savePlot(fig,outputDir,'03_path_comparison');
writetable(pathSummary,fullfile(outputDir,'path_summary.csv')); clear E;

% 4. Preserve paired/comparable criteria; diagonal means equal errors.
C=load_sweep_data('attitude_variant_comparisons',root);
fig=figure('Color','w','Name','Paired attitude variants'); counts=table();
for m=1:3
    subplot(1,3,m);hold on;
    population=C.family=="primary" & C.condition_id~="GPS_YAW90" & C.data_scope=="all_data" & C.method==methods(m);
    comparable=C.comparison_status=="COMPARABLE_CASE_METRIC";
    good=population & comparable & finiteMask(C.rpy_rmse_m) & finiteMask(C.yaw_rmse_m) & C.rpy_rmse_m>0 & C.yaw_rmse_m>0;
    x=C.yaw_rmse_m(good);y=C.rpy_rmse_m(good);
    loglog(x,y,'.','MarkerSize',3);
    if ~isempty(x)
        limits=[min([x;y]),max([x;y])];
        if limits(1)==limits(2),limits=limits.*[.9,1.1];end
        plot(limits,limits,'k--');xlim(limits);ylim(limits);
    end
    set(gca,'XScale','log','YScale','log');grid on;
    xlabel('YAW ONLY RMSE (m)');ylabel('RPY IMU RMSE (m)');
    title(sprintf('%s: %d plotted / %d cases',char(methods(m)),nnz(good),nnz(population)),'Interpreter','none');
    counts=[counts;table(methods(m),nnz(population),nnz(good),...
        'VariableNames',{'method','population_cases','comparable_positive_finite_cases'})]; %#ok<AGROW>
end
savePlot(fig,outputDir,'04_paired_attitude_variants');writetable(counts,fullfile(outputDir,'paired_plot_counts.csv'));clear C;

% 5. OFAT keeps scope, path, method and variant separate.
F=load_sweep_data('sensitivity_evaluation_metrics',root);
scenarios=unique(F.scenario_id,'stable'); sensitivitySummary=table();
for scope=["all_data","matched_200"]
 fig=figure('Color','w','Name',char("Sensitivity "+scope));
 for p=1:2
    if p==1,path="P0";else,path="P2";end
    subplot(2,1,p);hold on;
    for m=1:3
     for v=1:2
        means=nan(numel(scenarios),1);
        for k=1:numel(scenarios)
            take=F.scenario_id==scenarios(k) & F.data_scope==scope & F.path_id==path & F.method==methods(m) & F.attitude_variant==variants(v);
            values=F.position_3d_rmse_m(take);means(k)=finiteMean(values);
            row=table(scope,path,scenarios(k),methods(m),variants(v),nnz(take),nnz(finiteMask(values)),means(k),...
                'VariableNames',{'data_scope','path','scenario','method','variant','total_cases','finite_metric_cases','mean_case_rmse_m'});
            sensitivitySummary=[sensitivitySummary;row]; %#ok<AGROW>
        end
        semilogy(1:numel(scenarios),means,'-o','MarkerSize',3,'DisplayName',char(methods(m)+" / "+variants(v)));
     end
    end
    set(gca,'YScale','log','XTick',1:numel(scenarios),'XTickLabel',cellstr(scenarios),'TickLabelInterpreter','none');xtickangle(65);grid on;
    title(char(path+" / "+scope),'Interpreter','none');ylabel('Mean case RMSE (m), log');
    if p==1,legend('Location','best','Interpreter','none');end
 end
 savePlot(fig,outputDir,char("05_sensitivity_"+scope));
end
writetable(sensitivitySummary,fullfile(outputDir,'sensitivity_summary.csv'));
fprintf('Saved figures and count-aware summaries to %s\n',outputDir);
end

function value=finiteMean(values)
values=values(finiteMask(values));
if isempty(values),value=NaN;else,value=mean(values);end
end
function mask=finiteMask(values)
mask=~isnan(values) & ~isinf(values);
end
function savePlot(fig,out,name)
set(fig,'PaperPositionMode','auto','Position',[100,100,1400,850]);
savefig(fig,fullfile(out,[name '.fig']));
print(fig,fullfile(out,[name '.png']),'-dpng','-r200');
print(fig,fullfile(out,[name '.pdf']),'-dpdf','-bestfit');
end
