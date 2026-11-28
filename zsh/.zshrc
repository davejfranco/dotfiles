[[ $- != *i* ]] && return

# Platform-specific config lives in ~/.config/zsh:
#   macos.zsh    work Mac (oh-my-zsh, p10k, Homebrew)
#   omarchy.zsh  personal PC (Omarchy defaults), layered under linux.zsh
#   linux.zsh    any Linux host: Omarchy, Debian/Ubuntu dev servers
# Override detection with ZSH_PLATFORM=macos|omarchy|linux.
ZSH_CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/zsh"

# Keep PATH/fpath free of duplicates no matter how many files prepend to them.
typeset -U path fpath

if [[ -z "$ZSH_PLATFORM" ]]; then
  case "$OSTYPE" in
    darwin*) ZSH_PLATFORM=macos ;;
    linux*)
      if [[ -d /usr/share/omarchy-zsh ]]; then
        ZSH_PLATFORM=omarchy
      else
        ZSH_PLATFORM=linux
      fi
      ;;
  esac
fi

# Completion dirs must be on fpath before any platform file runs compinit.
fpath=(~/.grok/completions/zsh $fpath)

case "$ZSH_PLATFORM" in
  macos)
    source "$ZSH_CONFIG_DIR/macos.zsh"
    ;;
  omarchy)
    source "$ZSH_CONFIG_DIR/omarchy.zsh"
    source "$ZSH_CONFIG_DIR/linux.zsh"
    ;;
  linux)
    source "$ZSH_CONFIG_DIR/linux.zsh"
    ;;
esac

# ---- Shared across every host ----

export EDITOR=nvim

# Git
export GPG_TTY=$TTY

# Go
export PATH=$PATH:/usr/local/go/bin
export PATH=$PATH:~/go/bin
export GOPRIVATE="github.com/davejfranco/*"
export GOBIN=~/go/bin

# Ruby environments are optional on every host.
export PATH="$HOME/.rbenv/bin:$PATH"
if (( $+commands[rbenv] )); then
  eval "$(rbenv init - zsh)"
fi

# opencode
export PATH="$HOME/.opencode/bin:$PATH"

# grok
export PATH="$HOME/.grok/bin:$PATH"

# Aliases
alias vim='nvim'
alias python='python3'
alias k='kubectl'
alias ono-claude='CLAUDE_CONFIG_DIR=~/.ono-claude claude'

# Secrets and per-machine overrides (not tracked)
[[ -f ~/.secrets ]] && source ~/.secrets
[[ -f ~/.zshrc.local ]] && source ~/.zshrc.local
