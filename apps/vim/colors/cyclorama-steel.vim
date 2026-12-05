" Cyclorama Steel (LX 263 · Dark) for Classic Vim
" Generated from brand/rfs.tokens.json (rfs-brand v2.3.2) · https://github.com/Real-Fruit-Snacks/rfs-themes

hi clear
if exists("syntax_on")
  syntax reset
endif

set background=dark
let g:colors_name = "cyclorama-steel"

if has("terminal")
  let g:terminal_ansi_colors = [
        \ '#0C0C10', '#FF5C6C', '#3DDC97', '#FFC247',
        \ '#74B8E8', '#C996F5', '#56D4E0', '#D6D8E0',
        \ '#8C96A6', '#FF9254', '#6CE8B2', '#FFD475',
        \ '#99CDF2', '#DCB8FA', '#85E3EC', '#F4F5F8'
        \ ]
endif

hi! Normal guifg=#F4F5F8 ctermfg=255 guibg=#050507 ctermbg=232 gui=NONE cterm=NONE
hi! NormalNC guifg=#D6DCE4 ctermfg=253 guibg=#050507 ctermbg=232 gui=NONE cterm=NONE
hi! NormalFloat guifg=#F4F5F8 ctermfg=255 guibg=#0C0C10 ctermbg=233 gui=NONE cterm=NONE
hi! FloatBorder guifg=#637284 ctermfg=60 guibg=#0C0C10 ctermbg=233 gui=NONE cterm=NONE
hi! EndOfBuffer guifg=#27313D ctermfg=236 guibg=#050507 ctermbg=232 gui=NONE cterm=NONE
hi! NonText guifg=#637284 ctermfg=60 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! SpecialKey guifg=#637284 ctermfg=60 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Whitespace guifg=#27313D ctermfg=236 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Cursor guifg=#050507 ctermfg=232 guibg=#74B8E8 ctermbg=110 gui=NONE cterm=NONE
hi! CursorLine guifg=NONE ctermfg=NONE guibg=#131820 ctermbg=234 gui=NONE cterm=NONE
hi! CursorColumn guifg=NONE ctermfg=NONE guibg=#131820 ctermbg=234 gui=NONE cterm=NONE
hi! ColorColumn guifg=NONE ctermfg=NONE guibg=#0C0C10 ctermbg=233 gui=NONE cterm=NONE
hi! LineNr guifg=#8C96A6 ctermfg=103 guibg=#050507 ctermbg=232 gui=NONE cterm=NONE
hi! CursorLineNr guifg=#74B8E8 ctermfg=110 guibg=#131820 ctermbg=234 gui=bold cterm=bold
hi! SignColumn guifg=#B3B5C0 ctermfg=250 guibg=#050507 ctermbg=232 gui=NONE cterm=NONE
hi! FoldColumn guifg=#8C96A6 ctermfg=103 guibg=#050507 ctermbg=232 gui=NONE cterm=NONE
hi! Folded guifg=#B3B5C0 ctermfg=250 guibg=#0C0C10 ctermbg=233 gui=italic cterm=italic
hi! VertSplit guifg=#27313D ctermfg=236 guibg=#050507 ctermbg=232 gui=NONE cterm=NONE
hi! WinSeparator guifg=#27313D ctermfg=236 guibg=#050507 ctermbg=232 gui=NONE cterm=NONE
hi! Visual guifg=NONE ctermfg=NONE guibg=#1D3B57 ctermbg=237 gui=NONE cterm=NONE
hi! VisualNOS guifg=NONE ctermfg=NONE guibg=#15293D ctermbg=235 gui=NONE cterm=NONE
hi! Search guifg=#F4F5F8 ctermfg=255 guibg=#3B3117 ctermbg=236 gui=bold cterm=bold
hi! IncSearch guifg=#FFFFFF ctermfg=231 guibg=#18496B ctermbg=23 gui=bold cterm=bold
hi! CurSearch guifg=#FFFFFF ctermfg=231 guibg=#18496B ctermbg=23 gui=bold cterm=bold
hi! MatchParen guifg=#74B8E8 ctermfg=110 guibg=#1A222E ctermbg=235 gui=bold cterm=bold
hi! StatusLine guifg=#FFFFFF ctermfg=231 guibg=#18496B ctermbg=23 gui=bold cterm=bold
hi! StatusLineNC guifg=#B3B5C0 ctermfg=250 guibg=#0C0C10 ctermbg=233 gui=NONE cterm=NONE
hi! TabLine guifg=#B3B5C0 ctermfg=250 guibg=#07080B ctermbg=232 gui=NONE cterm=NONE
hi! TabLineFill guifg=#B3B5C0 ctermfg=250 guibg=#07080B ctermbg=232 gui=NONE cterm=NONE
hi! TabLineSel guifg=#F4F5F8 ctermfg=255 guibg=#050507 ctermbg=232 gui=bold cterm=bold
hi! WildMenu guifg=#FFFFFF ctermfg=231 guibg=#18496B ctermbg=23 gui=bold cterm=bold
hi! Pmenu guifg=#F4F5F8 ctermfg=255 guibg=#0C0C10 ctermbg=233 gui=NONE cterm=NONE
hi! PmenuSel guifg=#FFFFFF ctermfg=231 guibg=#18496B ctermbg=23 gui=bold cterm=bold
hi! PmenuSbar guifg=NONE ctermfg=NONE guibg=#131820 ctermbg=234 gui=NONE cterm=NONE
hi! PmenuThumb guifg=NONE ctermfg=NONE guibg=#637284 ctermbg=60 gui=NONE cterm=NONE
hi! QuickFixLine guifg=#F4F5F8 ctermfg=255 guibg=#1D3B57 ctermbg=237 gui=bold cterm=bold
hi! Title guifg=#74B8E8 ctermfg=110 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Directory guifg=#FF9254 ctermfg=209 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! ErrorMsg guifg=#FF5C6C ctermfg=203 guibg=#050507 ctermbg=232 gui=bold cterm=bold
hi! WarningMsg guifg=#FFC247 ctermfg=215 guibg=#050507 ctermbg=232 gui=bold cterm=bold
hi! MoreMsg guifg=#3DDC97 ctermfg=78 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! ModeMsg guifg=#74B8E8 ctermfg=110 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Question guifg=#FF9254 ctermfg=209 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! SpellBad guifg=NONE ctermfg=NONE guibg=NONE ctermbg=NONE gui=undercurl cterm=underline guisp=#FF5C6C
hi! SpellCap guifg=NONE ctermfg=NONE guibg=NONE ctermbg=NONE gui=undercurl cterm=underline guisp=#FFC247
hi! SpellLocal guifg=NONE ctermfg=NONE guibg=NONE ctermbg=NONE gui=undercurl cterm=underline guisp=#FF9254
hi! SpellRare guifg=NONE ctermfg=NONE guibg=NONE ctermbg=NONE gui=undercurl cterm=underline guisp=#C996F5
hi! DiffAdd guifg=#3DDC97 ctermfg=78 guibg=#0D291E ctermbg=234 gui=NONE cterm=NONE
hi! DiffChange guifg=#FF9254 ctermfg=209 guibg=#13293D ctermbg=235 gui=NONE cterm=NONE
hi! DiffDelete guifg=#FF5C6C ctermfg=203 guibg=#301218 ctermbg=234 gui=NONE cterm=NONE
hi! DiffText guifg=#F4F5F8 ctermfg=255 guibg=#1D3B57 ctermbg=237 gui=bold cterm=bold
hi! Comment guifg=#8C96A6 ctermfg=103 guibg=NONE ctermbg=NONE gui=italic cterm=italic
hi! Constant guifg=#C996F5 ctermfg=177 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! String guifg=#FFC247 ctermfg=215 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Character guifg=#FFC247 ctermfg=215 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Number guifg=#3DDC97 ctermfg=78 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Boolean guifg=#C996F5 ctermfg=177 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Float guifg=#3DDC97 ctermfg=78 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Identifier guifg=#F4F5F8 ctermfg=255 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Function guifg=#FF9254 ctermfg=209 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Statement guifg=#74B8E8 ctermfg=110 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Conditional guifg=#74B8E8 ctermfg=110 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Repeat guifg=#74B8E8 ctermfg=110 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Label guifg=#FFB07A ctermfg=216 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Operator guifg=#D6D8E0 ctermfg=253 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Keyword guifg=#74B8E8 ctermfg=110 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Exception guifg=#FF5C6C ctermfg=203 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! PreProc guifg=#99CDF2 ctermfg=117 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Include guifg=#74B8E8 ctermfg=110 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Define guifg=#74B8E8 ctermfg=110 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Macro guifg=#FF9254 ctermfg=209 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! PreCondit guifg=#99CDF2 ctermfg=117 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Type guifg=#56D4E0 ctermfg=80 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! StorageClass guifg=#74B8E8 ctermfg=110 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Structure guifg=#56D4E0 ctermfg=80 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Typedef guifg=#56D4E0 ctermfg=80 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Special guifg=#FFB07A ctermfg=216 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! SpecialChar guifg=#C996F5 ctermfg=177 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Tag guifg=#FF5C6C ctermfg=203 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Delimiter guifg=#B3B5C0 ctermfg=250 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! SpecialComment guifg=#8C96A6 ctermfg=103 guibg=NONE ctermbg=NONE gui=bold cterm=bold
hi! Debug guifg=#FFC247 ctermfg=215 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Underlined guifg=#FF9254 ctermfg=209 guibg=NONE ctermbg=NONE gui=underline cterm=underline
hi! Ignore guifg=#8C96A6 ctermfg=103 guibg=NONE ctermbg=NONE gui=NONE cterm=NONE
hi! Error guifg=#FFFFFF ctermfg=231 guibg=#C92438 ctermbg=161 gui=bold cterm=bold
hi! Todo guifg=#050507 ctermfg=232 guibg=#FFC247 ctermbg=215 gui=bold cterm=bold
