% Development utility. The submission only needs the exported model and script.
load_system('simulink')
mdl='cw2_release';
new_system(mdl)
set_param(mdl,'Solver','ode4','FixedStep','dt','StopTime','duration_s',...
    'SaveTime','on','TimeSaveName','tout','ReturnWorkspaceOutputs','on',...
    'SaveOutput','off','SignalLogging','off')
block(mdl,'Sources/Constant','Target',[35 247 110 283],'Value','seek','SampleTime','0')
titles={'A Full feedback','B Full forward','C Reduced feedback','D Reduced forward','E Sampled reduced feedback'};
for j=1:5
    name=titles{j};
    s=[mdl '/' name];
    top=34+(j-1)*106;
    add_block('built-in/Subsystem',s,'Position',[220 top 480 top+64],...
        'BackgroundColor','lightBlue','ContentPreviewEnabled','off')
    block(mdl,'Sinks/To Workspace',['Run ' num2str(j)],[590 top+14 706 top+50],...
        'VariableName',sprintf('run%d',j),'SaveFormat','Array','MaxDataPoints','inf')
    c=sprintf('design(%d).',j);
    block(s,'Ports & Subsystems/In1','r',[30 83 60 97])
    block(s,'Math Operations/Sum','Motor demand',[372 74 404 106],'Inputs','|+-','ShowName','off')
    block(s,'Discontinuities/Saturation','Voltage limit',[520 70 574 110],...
        'UpperLimit','Vlim','LowerLimit','-Vlim')
    block(s,'Continuous/State-Space','HDD',[685 65 797 115],...
        'A','A','B','B','C','C','D','0','X0','0')
    block(s,'Signal Routing/Mux','Log',[963 70 968 190],'Inputs','3','DisplayOption','bar')
    block(s,'Ports & Subsystems/Out1','Signals',[1037 123 1067 137])
    wire(mdl,'Target/1',[name '/1'],'')
    wire(mdl,[name '/1'],['Run ' num2str(j) '/1'],'y  u  demand')
    if j==5
        lib='Discrete/Discrete State-Space'; opt={'SampleTime','sample_s'};
    else
        lib='Continuous/State-Space'; opt={};
    end
    block(s,lib,'Observer and K',[313 245 443 315],'Orientation','left','NamePlacement','alternate',...
        'A',[c 'F'],'B',[c 'G'],'C',[c 'H'],'D',[c 'D'],'X0','0',opt{:})
    if ismember(j,[2 4])
        block(s,'Sources/Constant','Zero',[224 72 265 108],'Value','0')
        block(s,'Math Operations/Sum','Measured minus target',[562 264 594 296],'ShowName','off',...
            'Orientation','left','Inputs','|+-')
        wire(s,'Zero/1','Motor demand/1','')
        wire(s,'HDD/1','Measured minus target/1','')
        wire(s,'r/1','Measured minus target/2','r (m)')
        wire(s,'Measured minus target/1','Observer and K/1','y - r')
    else
        block(s,'Math Operations/Gain','Reference gain',[172 68 252 112],'Gain',[c 'N'])
        wire(s,'r/1','Reference gain/1','r (m)')
        wire(s,'Reference gain/1','Motor demand/1','Nr (V)')
        wire(s,'HDD/1','Observer and K/1','')
    end
    wire(s,'Observer and K/1','Motor demand/2','v')
    wire(s,'Motor demand/1','Voltage limit/1','cmd (V)')
    wire(s,'Voltage limit/1','HDD/1','u (V)')
    wire(s,'HDD/1','Log/1','y')
    wire(s,'Voltage limit/1','Log/2','')
    wire(s,'Motor demand/1','Log/3','')
    wire(s,'Log/1','Signals/1','')
    note=Simulink.Annotation(s,'Logged columns    1  Head position (m)      2  Applied voltage (V)      3  Requested voltage (V)');
    note.Position=[190 396];
    set_param(s,'ZoomFactor','FitSystem')
end
note=Simulink.Annotation(mdl,'Run HDD_Control.m first. Open each subsystem to follow its feedback path.');
note.Position=[100 570];
set_param(mdl,'ZoomFactor','FitSystem')
save_system(mdl)
Simulink.exportToVersion(mdl,'HDD_Seek.slx','R2025a')
close_system(mdl,0)
function block(s,lib,n,pos,varargin)
add_block(['simulink/' lib],[s '/' n],'Position',pos,varargin{:})
end
function wire(s,from,to,label)
h=add_line(s,from,to,'autorouting','on');
if ~isempty(label), set_param(h,'Name',label); end
end


