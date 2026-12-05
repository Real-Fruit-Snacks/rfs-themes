# Cyclorama Steel (LX 263 · Dark) for tmux
# Generated from brand/rfs.tokens.json (rfs-brand v2.3.2) · https://github.com/Real-Fruit-Snacks/rfs-themes

set -g status on
set -g status-interval 5
set -g status-justify left
set -g status-style "bg=#07080B,fg=#D6DCE4"

# Session pill (left) and host/clock telemetry (right)
set -g status-left-length 40
set -g status-right-length 80
set -g status-left "#[bg=#18496B,fg=#FFFFFF,bold] #S #[bg=#07080B,fg=#637284] "
set -g status-right "#[fg=#B3B5C0]%Y-%m-%d #[fg=#FF9254,bold]%H:%M #[bg=#BD4811,fg=#FFFFFF,bold] #h "

# Window tabs
setw -g window-status-separator " "
setw -g window-status-style "bg=#07080B,fg=#B3B5C0"
setw -g window-status-format " #I:#W "
setw -g window-status-current-style "bg=#BD4811,fg=#FFFFFF,bold"
setw -g window-status-current-format " #I:#W#F "
setw -g window-status-activity-style "bg=#131820,fg=#FFC247,bold"
setw -g window-status-bell-style "bg=#C92438,fg=#FFFFFF,bold"

# Pane borders & active indicator
set -g pane-border-style "fg=#27313D"
set -g pane-active-border-style "fg=#74B8E8"
set -g display-panes-colour "#B3B5C0"
set -g display-panes-active-colour "#74B8E8"

# Messages, command prompt, and copy-mode selection
set -g message-style "bg=#0C0C10,fg=#74B8E8,bold"
set -g message-command-style "bg=#0C0C10,fg=#FF9254,bold"
setw -g mode-style "bg=#1D3B57,fg=#F4F5F8,bold"
setw -g clock-mode-colour "#74B8E8"
