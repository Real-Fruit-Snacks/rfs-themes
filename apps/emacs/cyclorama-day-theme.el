;;; cyclorama-day-theme.el --- Cyclorama Day (LX 512 Light) theme -*- lexical-binding: t; -*-

;; Author: Real-Fruit-Snacks
;; URL: https://github.com/Real-Fruit-Snacks/rfs-themes
;; Version: 2.3.2
;; Package-Requires: ((emacs "27.1"))

;;; Commentary:
;; Crisp #F5F7F9 Alabaster Day light workspace with white panels, burnt Beacon links, and Steel buttons.
;; Generated deterministically from brand/rfs.tokens.json (rfs-brand v2.3.2).

;;; Code:

(deftheme cyclorama-day
  "Cyclorama Day (LX 512 Light) — Alabaster Day.")

(let ((class '((class color) (min-colors 89)))
      (bg "#F5F7F9")
      (rail "#EAEEF2")
      (code-bg "#EEF2F5")
      (surface "#FFFFFF")
      (raised "#E3E8EE")
      (overlay "#D7DFE8")
      (border "#C8D0DA")
      (border-strong "#6E7682")
      (fg "#0D1016")
      (fg-soft "#252A34")
      (mute "#474D59")
      (subtle "#58606E")
      (accent "#AD3D0A")
      (accent-fill "#18496B")
      (secondary "#164669")
      (signal "#127247")
      (warning "#885800")
      (fault "#B91C2E")
      (fault-fill "#B91C2E")
      (cyan "#0E6674")
      (sel-bg "#C6DAEB")
      (find-bg "#F5DFB0")
      (diff-add "#D9F0E4")
      (diff-del "#F8DADF")
      (diff-chg "#DCE8F3")
      (cursor "#AD3D0A")
      (kw "#164669")
      (fn "#AD3D0A")
      (str "#885800")
      (num "#127247")
      (cmt "#58606E")
      (typ "#0E6674")
      (cst "#6B38B8")
      (prop "#1F547A")
      (param "#943207"))

  (custom-theme-set-faces
   'cyclorama-day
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
   'cyclorama-day
   `(ansi-color-names-vector ["#0D1016" "#B91C2E" "#127247" "#885800" "#164669" "#6B38B8" "#0E6674" "#E3E8EE"])))

;;;###autoload
(when load-file-name
  (add-to-list 'custom-theme-load-path
               (file-name-as-directory (file-name-directory load-file-name))))

(provide-theme 'cyclorama-day)

;;; cyclorama-day-theme.el ends here
