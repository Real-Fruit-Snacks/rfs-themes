# Cyclorama Dawn (LX 263 · Dark) for tmux
# Generated from brand/rfs.tokens.json (rfs-brand v2.3.2) · https://github.com/Real-Fruit-Snacks/rfs-themes

set -g status on
set -g status-interval 5
set -g status-justify left
set -g status-style "bg=#070709,fg=#D6D8E0"

# Session pill (left) and host/clock telemetry (right)
set -g status-left-length 40
set -g status-right-length 80
set -g status-left "#[bg=#BD4811,fg=#FFFFFF,bold] #S #[bg=#070709,fg=#62646D] "
set -g status-right "#[fg=#B3B5C0]%Y-%m-%d #[fg=#74B8E8,bold]%H:%M #[bg=#18496B,fg=#FFFFFF,bold] #h "

# Window tabs
setw -g window-status-separator " "
setw -g window-status-style "bg=#070709,fg=#B3B5C0"
setw -g window-status-format " #I:#W "
setw -g window-status-current-style "bg=#18496B,fg=#FFFFFF,bold"
setw -g window-status-current-format " #I:#W#F "
setw -g window-status-activity-style "bg=#14141A,fg=#FFC247,bold"
setw -g window-status-bell-style "bg=#C92438,fg=#FFFFFF,bold"

# Pane borders & active indicator
set -g pane-border-style "fg=#2A2C35"
set -g pane-active-border-style "fg=#FF9254"
set -g display-panes-colour "#B3B5C0"
set -g display-panes-active-colour "#FF9254"

# Messages, command prompt, and copy-mode selection
set -g message-style "bg=#0C0C10,fg=#FF9254,bold"
set -g message-command-style "bg=#0C0C10,fg=#74B8E8,bold"
setw -g mode-style "bg=#3D2B24,fg=#F4F5F8,bold"
setw -g clock-mode-colour "#FF9254"
