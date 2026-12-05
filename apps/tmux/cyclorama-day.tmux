# Cyclorama Day (LX 512 · Light) for tmux
# Generated from brand/rfs.tokens.json (rfs-brand v2.3.2) · https://github.com/Real-Fruit-Snacks/rfs-themes

set -g status on
set -g status-interval 5
set -g status-justify left
set -g status-style "bg=#EAEEF2,fg=#252A34"

# Session pill (left) and host/clock telemetry (right)
set -g status-left-length 40
set -g status-right-length 80
set -g status-left "#[bg=#18496B,fg=#FFFFFF,bold] #S #[bg=#EAEEF2,fg=#6E7682] "
set -g status-right "#[fg=#474D59]%Y-%m-%d #[fg=#164669,bold]%H:%M #[bg=#AD3D0A,fg=#FFFFFF,bold] #h "

# Window tabs
setw -g window-status-separator " "
setw -g window-status-style "bg=#EAEEF2,fg=#474D59"
setw -g window-status-format " #I:#W "
setw -g window-status-current-style "bg=#AD3D0A,fg=#FFFFFF,bold"
setw -g window-status-current-format " #I:#W#F "
setw -g window-status-activity-style "bg=#E3E8EE,fg=#885800,bold"
setw -g window-status-bell-style "bg=#B91C2E,fg=#FFFFFF,bold"

# Pane borders & active indicator
set -g pane-border-style "fg=#C8D0DA"
set -g pane-active-border-style "fg=#AD3D0A"
set -g display-panes-colour "#474D59"
set -g display-panes-active-colour "#AD3D0A"

# Messages, command prompt, and copy-mode selection
set -g message-style "bg=#FFFFFF,fg=#AD3D0A,bold"
set -g message-command-style "bg=#FFFFFF,fg=#164669,bold"
setw -g mode-style "bg=#C6DAEB,fg=#0D1016,bold"
setw -g clock-mode-colour "#AD3D0A"
