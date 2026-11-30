function tab=lab_metrics(r)
t=r.t;err=r.X(:,1:3)-r.ref(:,1:3);en=sqrt(sum(err.^2,2));
ey=atan2(sin(r.X(:,9)-r.ref(:,10)),cos(r.X(:,9)-r.ref(:,10)));
limited=any(r.cmd<=r.limitTolerance | r.cmd>=r.P(8)-r.limitTolerance,2);
names={'Overall'};masks={true(size(t))};
if r.caseId==2
 names=[names {'Helix','Radial','Circle','Hold'}];
 masks=[masks {t<630,t>=630 & t<660,t>=660 & t<780,t>=780}];
end
values=zeros(numel(names),6);
for j=1:numel(names)
 q=masks{j};w=r.omega(q,:);
 values(j,:)=[sqrt(mean(en(q).^2)),max(en(q)),sqrt(mean(ey(q).^2)),max(w(:)),100*mean(limited(q)),sum(q)];
end
tab=array2table(values,'VariableNames',{'PositionRMSE_m','MaxPositionError_m','YawRMSE_rad','PeakActualSpeed_rad_s','CommandAtLimit_percent','Samples'});
tab=addvars(tab,names','Before',1,'NewVariableNames','Phase');
end
