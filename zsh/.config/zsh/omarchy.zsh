# Personal PC: Omarchy's shell defaults. linux.zsh is sourced right after.
#
# zoptions sets history, keybindings and runs compinit; `all` loads Omarchy's
# envs, aliases, functions and inits (mise, starship, zoxide, fzf).

source /usr/share/omarchy-zsh/shell/zoptions
source /usr/share/omarchy-zsh/shell/all

# Prefer Omarchy's fzf completion on Tab if available
#if (( $+widgets[fzf-completion] )); then
#  bindkey '^I' fzf-completion
#fi
