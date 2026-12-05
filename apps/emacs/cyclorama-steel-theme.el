;;; cyclorama-steel-theme.el --- Cyclorama Steel (LX 263 Dark) theme -*- lexical-binding: t; -*-

;; Author: Real-Fruit-Snacks
;; URL: https://github.com/Real-Fruit-Snacks/rfs-themes
;; Version: 2.3.2
;; Package-Requires: ((emacs "27.1"))

;;; Commentary:
;; Cool steel-charcoal dark stage with Steel Blue controls and Beacon Orange highlights.
;; Generated deterministically from brand/rfs.tokens.json (rfs-brand v2.3.2).

;;; Code:

(deftheme cyclorama-steel
  "Cyclorama Steel (LX 263 Dark) — Steel Blue.")

(let ((class '((class color) (min-colors 89)))
      (bg "#050507")
      (rail "#07080B")
      (code-bg "#080A0E")
      (surface "#0C0C10")
      (raised "#131820")
      (overlay "#1A222E")
      (border "#27313D")
      (border-strong "#637284")
      (fg "#F4F5F8")
      (fg-soft "#D6DCE4")
      (mute "#B3B5C0")
      (subtle "#8C96A6")
      (accent "#74B8E8")
      (accent-fill "#18496B")
      (secondary "#FF9254")
      (signal "#3DDC97")
      (warning "#FFC247")
      (fault "#FF5C6C")
      (fault-fill "#C92438")
      (cyan "#56D4E0")
      (sel-bg "#1D3B57")
      (find-bg "#3B3117")
      (diff-add "#0D291E")
      (diff-del "#301218")
      (diff-chg "#13293D")
      (cursor "#74B8E8")
      (kw "#74B8E8")
      (fn "#FF9254")
      (str "#FFC247")
      (num "#3DDC97")
      (cmt "#8C96A6")
      (typ "#56D4E0")
      (cst "#C996F5")
      (prop "#99CDF2")
      (param "#FFB07A"))

  (custom-theme-set-faces
   'cyclorama-steel
   `(default ((,class (:background ,bg :foreground ,fg))))
   `(cursor ((,class (:background ,cursor))))
   `(fringe ((,class (:background ,bg :foreground ,subtle))))
   `(vertical-border ((,class (:foreground ,border))))
   `(window-divider ((,class (:foreground ,border))))
   `(hl-line ((,class (:background ,raised))))
   `(region ((,class (:background ,sel-bg))))
   `(secondary-selection ((,class (:background ,overlay))))
   `(highlight ((,class (:background ,raised :foreground ,accent))))
   `(isearch ((,class (:background ,accent-fill :foreground "#FFFFFF" :weight bold))))
   `(lazy-highlight ((,class (:background ,find-bg :foreground ,fg))))
   `(show-paren-match ((,class (:background ,overlay :foreground ,accent :weight bold))))
   `(show-paren-mismatch ((,class (:background ,fault-fill :foreground "#FFFFFF" :weight bold))))
   `(line-number ((,class (:background ,bg :foreground ,subtle))))
   `(line-number-current-line ((,class (:background ,raised :foreground ,accent :weight bold))))
   `(mode-line ((,class (:background ,accent-fill :foreground "#FFFFFF" :box (:line-width 1 :color ,accent-fill)))))
   `(mode-line-inactive ((,class (:background ,surface :foreground ,mute :box (:line-width 1 :color ,border)))))
   `(minibuffer-prompt ((,class (:foreground ,accent :weight bold))))
   `(link ((,class (:foreground ,secondary :underline t))))
   `(error ((,class (:foreground ,fault :weight bold))))
   `(warning ((,class (:foreground ,warning :weight bold))))
   `(success ((,class (:foreground ,signal :weight bold))))
   `(shadow ((,class (:foreground ,subtle))))
   `(tooltip ((,class (:background ,surface :foreground ,fg))))
   ;; Font-lock syntax faces
   `(font-lock-builtin-face ((,class (:foreground ,prop))))
   `(font-lock-comment-face ((,class (:foreground ,cmt :slant italic))))
   `(font-lock-comment-delimiter-face ((,class (:foreground ,cmt :slant italic))))
   `(font-lock-doc-face ((,class (:foreground ,mute :slant italic))))
   `(font-lock-constant-face ((,class (:foreground ,cst))))
   `(font-lock-function-name-face ((,class (:foreground ,fn :weight bold))))
   `(font-lock-keyword-face ((,class (:foreground ,kw :weight bold))))
   `(font-lock-string-face ((,class (:foreground ,str))))
   `(font-lock-type-face ((,class (:foreground ,typ :weight bold))))
   `(font-lock-variable-name-face ((,class (:foreground ,param))))
   `(font-lock-number-face ((,class (:foreground ,num))))
   `(font-lock-warning-face ((,class (:foreground ,warning :weight bold))))
   ;; Diff & Org
   `(diff-added ((,class (:background ,diff-add :foreground ,signal))))
   `(diff-removed ((,class (:background ,diff-del :foreground ,fault))))
   `(diff-changed ((,class (:background ,diff-chg :foreground ,secondary))))
   `(org-level-1 ((,class (:foreground ,accent :weight bold))))
   `(org-level-2 ((,class (:foreground ,secondary :weight bold))))
   `(org-level-3 ((,class (:foreground ,cyan :weight bold))))
   `(org-code ((,class (:background ,code-bg :foreground ,str))))
   `(org-block ((,class (:background ,code-bg :foreground ,fg-soft))))
   `(org-todo ((,class (:foreground ,fault :weight bold))))
   `(org-done ((,class (:foreground ,signal :weight bold))))
   `(tab-bar ((,class (:background ,rail :foreground ,mute))))
   `(tab-bar-tab ((,class (:background ,bg :foreground ,fg :weight bold))))
   `(tab-bar-tab-inactive ((,class (:background ,rail :foreground ,mute)))))

  (custom-theme-set-variables
   'cyclorama-steel
   `(ansi-color-names-vector ["#0C0C10" "#FF5C6C" "#3DDC97" "#FFC247" "#74B8E8" "#C996F5" "#56D4E0" "#D6D8E0"])))

;;;###autoload
(when load-file-name
  (add-to-list 'custom-theme-load-path
               (file-name-as-directory (file-name-directory load-file-name))))

(provide-theme 'cyclorama-steel)

;;; cyclorama-steel-theme.el ends here
