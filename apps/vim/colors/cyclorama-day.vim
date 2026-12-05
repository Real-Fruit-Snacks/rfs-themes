" Cyclorama Day (LX 512 · Light) for Classic Vim
" Generated from brand/rfs.tokens.json (rfs-brand v2.3.2) · https://github.com/Real-Fruit-Snacks/rfs-themes

hi clear
if exists("syntax_on")
  syntax reset
endif

set background=light
let g:colors_name = "cyclorama-day"

if has("terminal")
  let g:terminal_ansi_colors = [
        \ '#0D1016', '#B91C2E', '#127247', '#885800',
        \ '#164669', '#6B38B8', '#0E6674', '#E3E8EE',
        \ '#58606E', '#AD3D0A', '#0D5A37', '#704700',
        \ '#1F547A', '#572A9E', '#0A525E', '#FFFFFF'
        \ ]
endif

hi! Normal guifg=#0D1016 ctermfg=233 guibg=#F5F7F9 ctermbg=231 gui=NONE cterm=NONE
hi! NormalNC guifg=#252A34 ctermfg=236 guibg=#F5F7F9 ctermbg=231 gui=NONE cterm=NONE
hi! NormalFloat guifg=#0D1016 ctermfg=233 guibg=#FFFFFF ctermbg=231 gui=NONE cterm=NONE
hi! FloatBorder guifg=#6E7682 ctermfg=243 guibg=#FFFFFF ctermbg=231 gui=NONE cterm=NONE
hi! EndOfBuffer guifg=#C8D0DA ctermfg=252 guibg=#F5F7F9 ctermbg=231 gui=NONE cterm=NONE
hi! NonText guifg=#6E7682 ctermfg=243 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! SpecialKey guifg=#6E7682 ctermfg=243 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Whitespace guifg=#C8D0DA ctermfg=252 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Cursor guifg=#FFFFFF ctermfg=231 guibg=#AD3D0A ctermbg=130 gui=NONE cterm=NONE
hi! CursorLine guifg=NONE ctermfg=NONE guibg=#E3E8EE ctermbg=254 gui=NONE cterm=NONE
hi! CursorColumn guifg=NONE ctermfg=NONE guibg=#E3E8EE ctermbg=254 gui=NONE cterm=NONE
hi! ColorColumn guifg=NONE ctermfg=NONE guibg=#FFFFFF ctermbg=231 gui=NONE cterm=NONE
hi! LineNr guifg=#58606E ctermfg=241 guibg=#F5F7F9 ctermbg=231 gui=NONE cterm=NONE
hi! CursorLineNr guifg=#AD3D0A ctermfg=130 guibg=#E3E8EE ctermbg=254 gui=bold cterm=bold
hi! SignColumn guifg=#474D59 ctermfg=239 guibg=#F5F7F9 ctermbg=231 gui=NONE cterm=NONE
hi! FoldColumn guifg=#58606E ctermfg=241 guibg=#F5F7F9 ctermbg=231 gui=NONE cterm=NONE
hi! Folded guifg=#474D59 ctermfg=239 guibg=#FFFFFF ctermbg=231 gui=italic cterm=italic
hi! VertSplit guifg=#C8D0DA ctermfg=252 guibg=#F5F7F9 ctermbg=231 gui=NONE cterm=NONE
hi! WinSeparator guifg=#C8D0DA ctermfg=252 guibg=#F5F7F9 ctermbg=231 gui=NONE cterm=NONE
hi! Visual guifg=NONE ctermfg=NONE guibg=#C6DAEB ctermbg=253 gui=NONE cterm=NONE
hi! VisualNOS guifg=NONE ctermfg=NONE guibg=#DCE7F0 ctermbg=254 gui=NONE cterm=NONE
hi! Search guifg=#0D1016 ctermfg=233 guibg=#F5DFB0 ctermbg=223 gui=bold cterm=bold
hi! IncSearch guifg=#FFFFFF ctermfg=231 guibg=#18496B ctermbg=23 gui=bold cterm=bold
hi! CurSearch guifg=#FFFFFF ctermfg=231 guibg=#18496B ctermbg=23 gui=bold cterm=bold
hi! MatchParen guifg=#AD3D0A ctermfg=130 guibg=#D7DFE8 ctermbg=254 gui=bold cterm=bold
hi! StatusLine guifg=#FFFFFF ctermfg=231 guibg=#18496B ctermbg=23 gui=bold cterm=bold
hi! StatusLineNC guifg=#474D59 ctermfg=239 guibg=#FFFFFF ctermbg=231 gui=NONE cterm=NONE
hi! TabLine guifg=#474D59 ctermfg=239 guibg=#EAEEF2 ctermbg=255 gui=NONE cterm=NONE
hi! TabLineFill guifg=#474D59 ctermfg=239 guibg=#EAEEF2 ctermbg=255 gui=NONE cterm=NONE
hi! TabLineSel guifg=#0D1016 ctermfg=233 guibg=#F5F7F9 ctermbg=231 gui=bold cterm=bold
hi! WildMenu guifg=#FFFFFF ctermfg=231 guibg=#18496B ctermbg=23 gui=bold cterm=bold
hi! Pmenu guifg=#0D1016 ctermfg=233 guibg=#FFFFFF ctermbg=231 gui=NONE cterm=NONE
hi! PmenuSel guifg=#FFFFFF ctermfg=231 guibg=#18496B ctermbg=23 gui=bold cterm=bold
hi! PmenuSbar guifg=NONE ctermfg=NONE guibg=#E3E8EE ctermbg=254 gui=NONE cterm=NONE
hi! PmenuThumb guifg=NONE ctermfg=NONE guibg=#6E7682 ctermbg=243 gui=NONE cterm=NONE
hi! QuickFixLine guifg=#0D1016 ctermfg=233 guibg=#C6DAEB ctermbg=253 gui=bold cterm=bold
hi! Title guifg=#AD3D0A ctermfg=130 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Directory guifg=#164669 ctermfg=23 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! ErrorMsg guifg=#B91C2E ctermfg=124 guibg=#F5F7F9 ctermbg=231 gui=bold cterm=bold
hi! WarningMsg guifg=#885800 ctermfg=94 guibg=#F5F7F9 ctermbg=231 gui=bold cterm=bold
hi! MoreMsg guifg=#127247 ctermfg=23 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! ModeMsg guifg=#AD3D0A ctermfg=130 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Question guifg=#164669 ctermfg=23 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! SpellBad guifg=NONE ctermfg=NONE guibg=NONE ctermbg=NONE gui=undercurl cterm=underline guisp=#B91C2E
hi! SpellCap guifg=NONE ctermfg=NONE guibg=NONE ctermbg=NONE gui=undercurl cterm=underline guisp=#885800
hi! SpellLocal guifg=NONE ctermfg=NONE guibg=NONE ctermbg=NONE gui=undercurl cterm=underline guisp=#164669
hi! SpellRare guifg=NONE ctermfg=NONE guibg=NONE ctermbg=NONE gui=undercurl cterm=underline guisp=#6B38B8
hi! DiffAdd guifg=#127247 ctermfg=23 guibg=#D9F0E4 ctermbg=254 gui=NONE cterm=NONE
hi! DiffChange guifg=#164669 ctermfg=23 guibg=#DCE8F3 ctermbg=254 gui=NONE cterm=NONE
hi! DiffDelete guifg=#B91C2E ctermfg=124 guibg=#F8DADF ctermbg=224 gui=NONE cterm=NONE
hi! DiffText guifg=#0D1016 ctermfg=233 guibg=#C6DAEB ctermbg=253 gui=bold cterm=bold
hi! Comment guifg=#58606E ctermfg=241 guibg=NONE ctermbg=NONE gui=italic cterm=italic
hi! Constant guifg=#6B38B8 ctermfg=61 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! String guifg=#885800 ctermfg=94 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Character guifg=#885800 ctermfg=94 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Number guifg=#127247 ctermfg=23 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Boolean guifg=#6B38B8 ctermfg=61 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Float guifg=#127247 ctermfg=23 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Identifier guifg=#0D1016 ctermfg=233 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Function guifg=#AD3D0A ctermfg=130 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Statement guifg=#164669 ctermfg=23 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Conditional guifg=#164669 ctermfg=23 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Repeat guifg=#164669 ctermfg=23 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Label guifg=#943207 ctermfg=94 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Operator guifg=#252A34 ctermfg=236 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Keyword guifg=#164669 ctermfg=23 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Exception guifg=#B91C2E ctermfg=124 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! PreProc guifg=#1F547A ctermfg=24 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Include guifg=#164669 ctermfg=23 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Define guifg=#164669 ctermfg=23 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Macro guifg=#AD3D0A ctermfg=130 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! PreCondit guifg=#1F547A ctermfg=24 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Type guifg=#0E6674 ctermfg=24 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! StorageClass guifg=#164669 ctermfg=23 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Structure guifg=#0E6674 ctermfg=24 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Typedef guifg=#0E6674 ctermfg=24 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Special guifg=#943207 ctermfg=94 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! SpecialChar guifg=#6B38B8 ctermfg=61 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Tag guifg=#B91C2E ctermfg=124 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Delimiter guifg=#474D59 ctermfg=239 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! SpecialComment guifg=#58606E ctermfg=241 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Debug guifg=#885800 ctermfg=94 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Underlined guifg=#164669 ctermfg=23 guibg=NONE ctermbg=NONE gui=underline cterm=underline
hi! Ignore guifg=#58606E ctermfg=241 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Error guifg=#FFFFFF ctermfg=231 guibg=#B91C2E ctermbg=124 gui=bold cterm=bold
hi! Todo guifg=#F5F7F9 ctermfg=231 guibg=#885800 ctermbg=94 gui=bold cterm=bold
