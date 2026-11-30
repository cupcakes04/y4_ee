function plot_practical4_reference(caseId)
dur=[190 790 190];t=(0:.02:dur(caseId))';r=zeros(numel(t),11);
for k=1:numel(t),r(k,:)=practical4_reference(t(k),caseId)';end
figure;
subplot(2,2,1);plot(t,r(:,1:3));ylabel('Position (m)');legend('N','E','D');grid on;
subplot(2,2,2);plot(t,r(:,4:6));ylabel('Velocity (m/s)');grid on;
subplot(2,2,3);plot(t,r(:,7:9));ylabel('Acceleration (m/s^2)');grid on;
subplot(2,2,4);plot(t,r(:,10:11));legend('Yaw (rad)','Yaw rate (rad/s)');grid on;
if ~exist('results','dir'),mkdir('results');end
saveas(gcf,fullfile('results',sprintf('reference_case%d.png',caseId)));
end
