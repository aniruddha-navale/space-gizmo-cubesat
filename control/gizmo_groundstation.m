%% Gizmo CubeSat - ground station commands
% How to use:
%   1) Start motor.slx with HARDWARE -> Run with IO.
%   2) Run this file once (press F5, or type gizmo_groundstation).
%   3) Then type sendTarget(angle) in the Command Window, e.g. sendTarget(90).

piIP = '192.168.1.50';   % Pi address. Check it on the Pi with: hostname -I

%% Uplink: send a target heading (degrees) to the CubeSat
sendTarget = @(deg) system(sprintf(['powershell -NoProfile -Command "' ...
  '$u=New-Object System.Net.Sockets.UdpClient(9091); ' ...
  '$b=[BitConverter]::GetBytes([double]%g); ' ...
  '[void]$u.Send($b,$b.Length,''%s'',9090); ' ...
  '[void]$u.Send($b,$b.Length,''127.0.0.1'',9090); $u.Close()"'], deg, piIP));
disp('Ground station ready. Use sendTarget(angle), e.g. sendTarget(90)')

%% Payload: read the BNO055 temperature for 10 seconds (motor.slx must be running)
rto = get_param('motor/TempDouble','RuntimeObject');
if isempty(rto)
    disp('motor.slx is not running. Click Run with IO, then run this section again (Ctrl+Enter).')
else
    for k = 1:10
        fprintf('Temperature: %.0f degC\n', rto.OutputPort(1).Data);
        pause(1);
    end
end
