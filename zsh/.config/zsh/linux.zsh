# Any Linux host: Omarchy PC or a Debian/Ubuntu dev server.
# Keep this generic: guard anything that may not be installed.

# Prefer the local systemd agent when present, but keep a forwarded agent
# socket on remote hosts where this local socket does not exist.
if [[ -S "$XDG_RUNTIME_DIR/ssh-agent.socket" ]]; then
  export SSH_AUTH_SOCK="$XDG_RUNTIME_DIR/ssh-agent.socket"
fi

# Local bins (Debian doesn't add these by default)
export PATH="$HOME/.local/bin:$PATH"

# Ruby user gems, whatever version is installed
for _gem_bin in ~/.local/share/gem/ruby/*/bin(N); do
  export PATH="$_gem_bin:$PATH"
done
unset _gem_bin

# Basic shell options when Omarchy hasn't set them already
if [[ "$ZSH_PLATFORM" != omarchy ]]; then
  bindkey -e
  HISTFILE=~/.zsh_history
  HISTSIZE=32768
  SAVEHIST=32768
  setopt APPEND_HISTORY SHARE_HISTORY HIST_IGNORE_ALL_DUPS HIST_IGNORE_SPACE
  setopt AUTO_CD INTERACTIVE_COMMENTS
  zstyle ':completion:*' matcher-list 'm:{a-zA-Z}={A-Za-z}'
  zstyle ':completion:*' menu select
fi

# Completion, unless something (Omarchy's zoptions) already initialized it
if (( ! $+functions[compdef] )); then
  autoload -Uz compinit
  mkdir -p "${XDG_CACHE_HOME:-$HOME/.cache}"
  compinit -d "${XDG_CACHE_HOME:-$HOME/.cache}/zcompdump-${ZSH_VERSION}"
fi

# Tools Omarchy initializes itself; set them up elsewhere if installed.
if (( $+commands[zoxide] )) && (( ! $+functions[__zoxide_z] )); then
  eval "$(zoxide init zsh)"
fi
if (( $+commands[mise] )) && (( ! $+functions[mise] )); then
  eval "$(mise activate zsh)"
fi
