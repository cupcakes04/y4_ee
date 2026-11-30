function lab_plot(r)
f=figure('Visible','off','Position',[100 100 1100 800]);t=r.t;
for j=1:3
 subplot(3,2,j);plot(t,r.X(:,j),t,r.ref(:,j),'--');grid on;
 labs={'North (m)','East (m)','Down (m)'};ylabel(labs{j});xlabel('Time (s)');legend('Actual','Reference');
end
subplot(3,2,4);plot(t,unwrap(r.X(:,9))*180/pi,t,r.ref(:,10)*180/pi,'--');grid on;ylabel('Yaw (deg)');xlabel('Time (s)');legend('Actual','Reference');
subplot(3,2,5);plot(t,r.X(:,7:8)*180/pi);hold on;plot(t,r.att(:,1:2)*180/pi,'--');grid on;
ylabel('Tilt (deg)');xlabel('Time (s)');legend('Roll','Pitch','Desired roll','Desired pitch');
subplot(3,2,6);plot(t,r.omega);hold on;plot(t,r.cmd,'--');grid on;
ylabel('Rotor speed (rad/s)');xlabel('Time (s)');title('Solid actual; dashed limited commands');
saveas(f,fullfile(r.folder,'tracking_plots.png'));close(f);
f=figure('Visible','off');plot3(r.X(:,1),r.X(:,2),-r.X(:,3));hold on;plot3(r.ref(:,1),r.ref(:,2),-r.ref(:,3),'--');
grid on;axis equal;xlabel('North (m)');ylabel('East (m)');zlabel('Height (m)');legend('Actual','Reference');
saveas(f,fullfile(r.folder,'path.png'));close(f);
end
