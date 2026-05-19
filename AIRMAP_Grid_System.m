clc;
clear;
close all;

%% =========================================================
% AIRMAP - INTERACTIVE GRID MAPPING SYSTEM
% =========================================================
% Features:
% - Loads high-resolution PNG/JPG map
% - Overlays 5m x 5m coordinate grid
% - Preserves original image aspect ratio
% - Zoom and pan supported
% - Click anywhere to view snapped coordinates
% - Coordinates shown in popup + command window
% =========================================================

%% =========================================================
% MAP SETTINGS
% =========================================================

mapWidth  = 450;   % meters
mapHeight = 250;   % meters

gridSize = 5;      % 5m grid spacing

%% =========================================================
% LOAD IMAGE
% =========================================================

[file,path] = uigetfile( ...
    {'*.png;*.jpg;*.jpeg'}, ...
    'Select Faculty Map');

if isequal(file,0)

    disp('No image selected.');
    return;

end

img = imread(fullfile(path,file));

%% =========================================================
% CREATE FIGURE
% =========================================================

fig = figure( ...
    'Name','AIRMAP Coordinate System', ...
    'NumberTitle','off', ...
    'Color','white');

ax = axes(fig);

hold(ax,'on');

%% =========================================================
% DISPLAY IMAGE
% =========================================================

image(ax,...
    [0 mapWidth],...
    [0 mapHeight],...
    img);

set(ax,'YDir','normal');

axis(ax,'equal');

xlim(ax,[0 mapWidth]);
ylim(ax,[0 mapHeight]);

%% =========================================================
% DRAW GRID
% =========================================================

% Vertical grid lines
for x = 0:gridSize:mapWidth

    line(ax,...
        [x x],...
        [0 mapHeight],...
        'Color',[0.8 0.8 0.8],...
        'LineWidth',0.5);

end

% Horizontal grid lines
for y = 0:gridSize:mapHeight

    line(ax,...
        [0 mapWidth],...
        [y y],...
        'Color',[0.8 0.8 0.8],...
        'LineWidth',0.5);

end

%% =========================================================
% AXIS LABELS
% =========================================================

xlabel(ax,'X Coordinate (m)');
ylabel(ax,'Y Coordinate (m)');

title(ax,'AIRMAP - Interactive Coordinate Grid');

%% =========================================================
% ENABLE ZOOM / PAN
% =========================================================

zoom(fig,'on');
pan(fig,'on');

%% =========================================================
% INVISIBLE CLICK LAYER
% =========================================================
% Needed for stable datacursor interaction

[X,Y] = meshgrid(0:gridSize:mapWidth, ...
                 0:gridSize:mapHeight);

Z = zeros(size(X));

hScatter = scatter3(ax,...
    X(:),...
    Y(:),...
    Z(:),...
    1,...
    'filled',...
    'MarkerFaceAlpha',0,...
    'MarkerEdgeAlpha',0);

%% =========================================================
% ENABLE DATA CURSOR MODE
% =========================================================

dcm = datacursormode(fig);

set(dcm,...
    'Enable','on',...
    'DisplayStyle','datatip',...
    'SnapToDataVertex','on');

% Custom coordinate display
set(dcm,...
    'UpdateFcn',@(obj,event) coordinateCallback(event));

%% =========================================================
% READY MESSAGE
% =========================================================

disp('=================================================');
disp('AIRMAP READY');
disp(' ');
disp('Mouse Wheel  -> Zoom');
disp('Hand Tool    -> Pan');
disp('Click Grid   -> View Coordinates');
disp('=================================================');

%% =========================================================
% CALLBACK FUNCTION
% =========================================================

function output_txt = coordinateCallback(event)

    pos = get(event,'Position');

    x = pos(1);
    y = pos(2);

    % Display in popup
    output_txt = {
        ['X Coordinate: ', num2str(x), ' m'], ...
        ['Y Coordinate: ', num2str(y), ' m']
        };

    % Display in command window
    fprintf('Selected Coordinate -> X: %.0f m | Y: %.0f m\n',x,y);

end