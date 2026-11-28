# Work Mac: oh-my-zsh + powerlevel10k + Homebrew.

# p10k instant prompt should stay as early as possible.
if [[ -r "${XDG_CACHE_HOME:-$HOME/.cache}/p10k-instant-prompt-${(%):-%n}.zsh" ]]; then
  source "${XDG_CACHE_HOME:-$HOME/.cache}/p10k-instant-prompt-${(%):-%n}.zsh"
fi

[[ "$TERM_PROGRAM" == "vscode" ]] && . "$(code --locate-shell-integration-path zsh)"

# Homebrew (before oh-my-zsh so brew-installed tools are on PATH)
eval "$(/opt/homebrew/bin/brew shellenv)"

# oh-my-zsh (runs compinit)
export ZSH="$HOME/.oh-my-zsh"
ZSH_THEME="powerlevel10k/powerlevel10k"
plugins=(git tmux)
source $ZSH/oh-my-zsh.sh

# To customize prompt, run `p10k configure` or edit ~/.p10k.zsh.
[[ -f ~/.p10k.zsh ]] && source ~/.p10k.zsh

# Docker Desktop
export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"

# Tailscale
alias tailscale="/Applications/Tailscale.app/Contents/MacOS/Tailscale"

# Terraform
alias tf='/opt/homebrew/bin/terraform'

# kubectl-argo-rollouts
alias kar='/usr/local/bin/kubectl-argo-rollouts'

# nvm
export NVM_DIR="$HOME/.nvm"
[[ -s "$NVM_DIR/nvm.sh" ]] && source "$NVM_DIR/nvm.sh"
[[ -s "$NVM_DIR/bash_completion" ]] && source "$NVM_DIR/bash_completion"

# pipx / local bins
export PATH="$PATH:$HOME/.local/bin"

# Cargo
export PATH="$HOME/.cargo/bin:$PATH"
