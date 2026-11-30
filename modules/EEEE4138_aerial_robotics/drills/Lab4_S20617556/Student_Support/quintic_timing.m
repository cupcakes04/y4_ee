function [S,Sdot,Sddot]=quintic_timing(t,t0,D)
% Return shape and physical-time derivatives. D is in seconds.
assert(D>0);s=min(1,max(0,(t-t0)/D));
S=10*s^3-15*s^4+6*s^5;
Sdot=(30*s^2-60*s^3+30*s^4)/D;
Sddot=(60*s-180*s^2+120*s^3)/D^2;
end
