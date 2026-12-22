#!/usr/bin/env bash
# The static tier of /idleflow:unslopify: finds, in a repo's UI source, the catalogue patterns
# (procedures/slop.md) that can be read from code without rendering it.
#
#   slop-scan.sh [--repo <dir>] [<file>...]
#
# Scans the tracked UI source files of the repo (the current directory unless --repo), or only the
# files named. A folder outside a git repository, or one git tracks nothing in, is scanned too:
# its files, less what an ignore file would usually leave out (dependencies, build output,
# caches), which it says on stderr. Prints one hit per line, tab-separated: <pattern id> <path:line> <the line, trimmed>.
# A pattern found for the whole repo rather than one line prints `-` as its place, and one found
# for a whole file prints line 0. Prints nothing
# when nothing is found. A hit is a lead for the auditor, never a verdict: whether the repo chose it
# is decided against its design system.
#
# A line holding `slop-ignore` is skipped; a file holding `slop-ignore-file` is skipped whole.
# Exit 0 after a scan, 2 on a usage error.
set -euo pipefail
export LC_ALL=C

repo=.
if [ "${1:-}" = --repo ]; then repo="${2:?--repo needs a folder}"; shift 2; fi
cd "$repo" 2>/dev/null || { echo "slop-scan: no folder $repo" >&2; exit 2; }
# the files the scan reads: git's tracked files, or, outside a repository, the folder's own
ingit=1; git rev-parse --git-dir >/dev/null 2>&1 || ingit=0
if [ "$ingit" = 1 ] && [ -z "$(git ls-files -- . 2>/dev/null | head -n 1)" ]; then ingit=0; untracked=1; else untracked=0; fi
SKIPPED_DIRS="node_modules bower_components jspm_packages vendor dist build out .next .nuxt .svelte-kit .output .cache .parcel-cache .turbo .vercel coverage target .venv venv __pycache__ .git .idleflow"
list_files() { # NUL-separated paths relative to the folder
  if [ "$ingit" = 1 ]; then git ls-files -z 2>/dev/null; return 0; fi
  local prune=() d
  for d in $SKIPPED_DIRS; do prune+=(-name "$d" -o); done
  find . \( -type d \( "${prune[@]}" -false \) -prune \) -o -type f -print0 2>/dev/null | while IFS= read -r -d '' f; do printf '%s\0' "${f#./}"; done
}
if [ "$ingit" = 0 ]; then
  if [ "$untracked" = 1 ]; then why="git tracks no file in $repo"; else why="$repo is not a git repository"; fi
  echo "slop-scan: $why, so its files were scanned, leaving out: $SKIPPED_DIRS" >&2
fi

is_ui_file() {
  case "$1" in
    *node_modules/*|*/dist/*|dist/*|*/build/*|build/*|*/vendor/*|vendor/*|.idleflow/*|*.min.*) return 1 ;;
    *.test.*|*.spec.*|*.stories.*|*__tests__/*|*__mocks__/*|test/*|*/test/*|tests/*|*/tests/*|*fixtures/*|e2e/*|*/e2e/*) return 1 ;;
    *.html|*.htm|*.css|*.scss|*.sass|*.less|*.js|*.jsx|*.ts|*.tsx|*.vue|*.svelte|*.astro|*.mdx) return 0 ;;
    # server-side templates are markup too
    *.blade.php|*.erb|*.ejs|*.hbs|*.handlebars|*.mustache|*.njk|*.twig|*.liquid|*.html.jinja|*.html.jinja2|*.html.j2|*.cshtml|*.razor|*.eex|*.heex|*.leex|*.jsp|*.gohtml|*.html.tmpl) return 0 ;;
  esac
  return 1
}

files=()
if [ "$#" -gt 0 ]; then
  unread=(); for f in "$@"; do [ -f "$f" ] || continue; if is_ui_file "$f"; then files+=("$f"); else unread+=("$f"); fi; done
  [ "${#unread[@]}" = 0 ] || echo "slop-scan: not a file type it reads, so not scanned: ${unread[*]}" >&2
else
  while IFS= read -r -d '' f; do is_ui_file "$f" && files+=("$f"); done < <(list_files)
fi
[ "${#files[@]}" -gt 0 ] || exit 0
skip="$(printf '%s\0' "${files[@]}" | xargs -0 grep -l 'slop-ignore-file' 2>/dev/null || true)"
# a generated file is nobody's design choice: one git marks linguist-generated, or whose first lines say
# it was generated, is left out
if [ "$ingit" = 1 ]; then
  skip="$skip
$(printf '%s\0' "${files[@]}" | git check-attr -z --stdin linguist-generated 2>/dev/null | tr '\0' '\n' | paste - - - | awk -F'\t' '$3 == "set" || $3 == "true" { print $1 }' || true)"
fi
for f in "${files[@]}"; do
  # only in a comment line of the first five, so code or text that mentions the words does not count
  if head -n 5 -- "$f" 2>/dev/null | awk 'tolower($0) ~ /^[ \t]*(\/\/|\/\*|\*|#|<!--)/ && tolower($0) ~ /@generated|do not edit|auto-?generated|this file (is|was) generated/ { f = 1 } END { exit !f }'; then skip="$skip
$f"; fi
done
kept=()
for f in "${files[@]}"; do
  case "
$skip
" in *"
$f
"*) ;; *) kept+=("$f") ;; esac
done
[ "${#kept[@]}" -gt 0 ] || exit 0
# whether the project has a reduced-motion rule is a fact about the whole repo, even when only some
# files are scanned
all=()
while IFS= read -r -d '' f; do is_ui_file "$f" && all+=("$f"); done < <(list_files)
rm_hits=""
[ "${#all[@]}" -eq 0 ] || rm_hits="$(printf '%s\0' "${all[@]}" | xargs -0 grep -lE 'prefers-reduced-motion|motion-reduce|motion-safe|useReducedMotion|reducedMotion' 2>/dev/null || true)"
reduced=0; [ -z "$rm_hits" ] || reduced=1

awk -v q="'" -v reduced="$reduced" '
BEGIN {
  re_ord = ">[ ]*0[1-9][ ]*<"
  re_ordq = "[\"" q "]0[1-9][.]?[\"" q "]"
  re_reb = "Not [^.<]+, (it" q "s|it is) "
  re_dead = "href=[\"" q "]#[\"" q "]|on[A-Z][a-z]+=\\{\\(\\) => \\{\\}\\}"
}
function hit(id, where, text) {
  gsub(/\t/, " ", text); sub(/^[ ]+/, "", text)
  if (length(text) > 120) text = substr(text, 1, 117) "..."
  printf "%s\t%s\t%s\n", id, where, text
}
function hexval(c) { return index("0123456789abcdef", tolower(c)) - 1 }
# hue (0-360), saturation and lightness (0-1) of an RGB colour, as HSL
function hsl(r, g, b,    mx, mn, d) {
  r /= 255; g /= 255; b /= 255
  mx = r; if (g > mx) mx = g; if (b > mx) mx = b
  mn = r; if (g < mn) mn = g; if (b < mn) mn = b
  L = (mx + mn) / 2; d = mx - mn
  if (d == 0) { H = 0; S = 0; return }
  S = (L > 0.5) ? d / (2 - mx - mn) : d / (mx + mn)
  if (mx == r) H = (g - b) / d + (g < b ? 6 : 0)
  else if (mx == g) H = (b - r) / d + 2
  else H = (r - g) / d + 4
  H *= 60
}
function bucket(where, text) {
  if (H >= 235 && H <= 290 && S >= 0.35 && L >= 0.3 && L <= 0.8) { hit("violet-accent", where, text); return }
  if (L >= 0.9 && L < 0.985 && H >= 30 && H <= 60 && S >= 0.15) { hit("cream-paper", where, text); return }
  if (H >= 5 && H <= 35 && S >= 0.45 && L >= 0.45 && L <= 0.75) { hit("terracotta-accent", where, text); return }
  if (H >= 65 && H <= 100 && S >= 0.7 && L >= 0.45 && L <= 0.7) { hit("acid-accent", where, text); return }
}
# hex colours: 3, 4, 6 or 8 digits (the alpha is ignored), never after `&` (an entity) or a word character
function colours(line, where,    s, hx, n, r, g, b, seen) {
  s = " " line; seen = 0
  while (match(s, /[^&0-9A-Za-z_]#[0-9a-fA-F][0-9a-fA-F][0-9a-fA-F][0-9a-fA-F]*([^0-9a-zA-Z_-]|$)/)) {
    hx = substr(s, RSTART + 2, RLENGTH - 2); sub(/[^0-9a-fA-F]+$/, "", hx)
    s = substr(s, RSTART + RLENGTH - 1)
    n = length(hx)
    if (n == 3 || n == 4) { r = hexval(substr(hx,1,1)) * 17; g = hexval(substr(hx,2,1)) * 17; b = hexval(substr(hx,3,1)) * 17 }
    else if (n == 6 || n == 8) { r = hexval(substr(hx,1,1)) * 16 + hexval(substr(hx,2,1)); g = hexval(substr(hx,3,1)) * 16 + hexval(substr(hx,4,1)); b = hexval(substr(hx,5,1)) * 16 + hexval(substr(hx,6,1)) }
    else continue
    hsl(r, g, b); bucket(where, line); seen = 1
  }
  return seen
}
# oklch(L C H): violet when its chroma shows a real colour and its hue sits in the violet band
function oklch_violet(line,    s, inner, p, k) {
  s = line
  while (match(s, /oklch\([^)]*\)/)) {
    inner = substr(s, RSTART + 6, RLENGTH - 7); s = substr(s, RSTART + RLENGTH)
    gsub(/deg|%/, "", inner); k = split(inner, p, /[ ,\/]+/)
    if (k >= 3 && p[1] == "") { p[1] = p[2]; p[2] = p[3]; p[3] = p[4] }
    if (k >= 3 && p[2] + 0 >= 0.08 && p[3] + 0 >= 272 && p[3] + 0 <= 320) return 1
  }
  return 0
}
# a hard offset shadow (no blur, an offset of 2px or more, mostly opaque, not inset), layer by layer, in
# CSS, a Tailwind arbitrary value, a shadow token or a boxShadow entry of a Tailwind config, and each use of
# such a token; END counts the uses of each offset, since the pattern is one value on many boxes, never
# one hard shadow
function hardshadow(line, where,    s, v, n) {
  s = tolower(line)
  if (FNR == 1) inbox = 0
  if (FILENAME ~ /tailwind\.config\.[cm]?[jt]s$/ && s ~ /boxshadow[ ]*:[ ]*\{/) { inbox = 1; return }
  if (inbox) {
    if (s ~ /^[ ]*\}/) { inbox = 0; return }
    if (match(s, "^[ ]*[\"" q "]?[a-z0-9-]+[\"" q "]?[ ]*:[ ]*[\"" q "`]")) {
      n = substr(s, RSTART, RLENGTH); v = substr(s, RSTART + RLENGTH)
      gsub("[\"" q "` ]", "", n); sub(/:.*/, "", n); sub("[\"" q "`].*", "", v)
      if (hardvalue(v)) defs["--shadow-" n] = hk
    }
    return
  }
  if (match(s, /--shadow[a-z0-9-]*[ ]*:[^;}]*/)) {
    n = substr(s, RSTART, RLENGTH); v = n; sub(/[ ]*:.*/, "", n); sub(/^[^:]*:[ ]*/, "", v)
    if (hardvalue(v)) { defs[n] = hk; return }
  }
  if (match(s, /box-shadow[ ]*:[^;}]*/)) {
    v = substr(s, RSTART, RLENGTH); sub(/^box-shadow[ ]*:[ ]*/, "", v)
    if (hardvalue(v)) use(hk, where, line)
  }
  if (match(s, "boxshadow[ ]*:[ ]*[\"" q "`][^\"" q "`]*")) {
    v = substr(s, RSTART, RLENGTH); sub("^boxshadow[ ]*:[ ]*[\"" q "`]", "", v)
    if (hardvalue(v)) use(hk, where, line)
  }
  while (match(s, /shadow-\[[^]]*\]/)) {
    v = substr(s, RSTART + 8, RLENGTH - 9); s = substr(s, RSTART + RLENGTH); gsub(/_/, " ", v)
    if (hardvalue(v)) use(hk, where, line)
  }
  s = tolower(line)
  while (match(s, /var\(--shadow[a-z0-9-]*\)/)) { use("var:" substr(s, RSTART + 4, RLENGTH - 5), where, line); s = substr(s, RSTART + RLENGTH) }
  s = " " tolower(line)
  while (match(s, "[ \"" q "`:]shadow-[a-z][a-z0-9-]*")) {
    v = substr(s, RSTART + 1, RLENGTH - 1); s = substr(s, RSTART + RLENGTH)
    use("var:--" v, where, line)
  }
}
# a shadow value, split at its top-level commas: 1 when a layer is hard, its offset key in hk
function hardvalue(v,    i, c, d, cur) {
  d = 0; cur = ""
  for (i = 1; i <= length(v); i++) {
    c = substr(v, i, 1)
    if (c == "(") d++
    if (c == ")") d--
    if (c == "," && d == 0) { if (hardlayer(cur)) return 1; cur = "" } else cur = cur c
  }
  return hardlayer(cur)
}
function hardlayer(l,    a, t, k, i, num, x, y) {
  if (l ~ /inset/) return 0
  # a faint shadow is not the kit: rgba()/hsla() fourth value, or a `/ alpha`, at 0.5 or under
  if (match(l, /(rgba|hsla)\([^)]*\)/)) { a = substr(l, RSTART, RLENGTH); gsub(/[^0-9.,]/, "", a); k = split(a, t, ","); if (k >= 4 && t[4] + 0 <= 0.5) return 0 }
  if (match(l, /\/[ ]*[0-9.]+%?[ ]*\)/)) { a = substr(l, RSTART + 1, RLENGTH - 2); if (a ~ /%/) { sub(/%/, "", a); a = a / 100 }; if (a + 0 <= 0.5) return 0 }
  if (match(l, /#[0-9a-f]+/)) { a = substr(l, RSTART + 1, RLENGTH - 1); if (length(a) == 8 && hexval(substr(a, 7, 1)) * 16 + hexval(substr(a, 8, 1)) <= 127) return 0; if (length(a) == 4 && hexval(substr(a, 4, 1)) <= 7) return 0 }
  while (match(l, /var\(--[a-z0-9-]+\)/)) l = substr(l, 1, RSTART - 1) " @" substr(l, RSTART + 6, RLENGTH - 7) " " substr(l, RSTART + RLENGTH)
  gsub(/[a-z]+\([^)]*\)|#[0-9a-f]+/, " ", l)
  k = split(l, t, /[ ]+/); i = 0
  for (j = 1; j <= k; j++) {
    if (t[j] ~ /^@/) { num[++i] = "v" substr(t[j], 2); continue }
    if (t[j] !~ /^-?[0-9.]+(px|rem|em)?$/) continue
    a = t[j]; if (a ~ /r?em$/) { sub(/r?em$/, "", a); a = a * 16 } else sub(/px$/, "", a)
    num[++i] = a + 0
  }
  if (i < 2 || (i >= 3 && num[3] != 0) || (i >= 4 && num[4] !~ /^v/ && num[4] < 0)) return 0
  x = num[1]; y = num[2]
  if (x !~ /^v/ && y !~ /^v/ && (x < 0 ? -x : x) < 2 && (y < 0 ? -y : y) < 2) return 0
  hk = x "," y
  return 1
}
function use(k, where, line) { nu++; uk[nu] = k; uw[nu] = where; ut[nu] = line }
function props(seg) {
  if (seg ~ /text-transform:[ ]*uppercase/) up = 1
  if (seg ~ /letter-spacing:[ ]*[0-9.]*[1-9]/) ls = 1
  if (seg ~ /border-(left|right|top):[ ]*([2-9]|[1-9][0-9])px/ || seg ~ /border-(left|right|top)-width:[ ]*([2-9]|[1-9][0-9])px/) side = 1
  if (seg ~ /border-radius:/) rad = 1
  if (seg ~ /(linear|radial|conic)-gradient\(/ && grad == "") grad = where
  if (seg ~ /background-clip:[ ]*text/) clip = 1
}
function endrule() {
  if (up && ls) hit("eyebrow-label", rstart, "uppercase with letter-spacing in one rule")
  if (side && rad) hit("side-stripe", rstart, "a thick one-side border on a rounded box in one rule")
  if (grad != "" && !clip) hit("gradient-surface", grad, "a gradient on a surface in one rule")
  inrule = 0
}
FNR == 1 {
  headsel = 0
  css = (FILENAME ~ /\.(css|scss|sass|less)$/)
  view = (FILENAME ~ /\.(html|htm|jsx|tsx|vue|svelte|astro|mdx|blade\.php|erb|ejs|hbs|handlebars|mustache|njk|twig|liquid|html\.jinja|html\.jinja2|html\.j2|cshtml|razor|eex|heex|leex|jsp|gohtml|html\.tmpl)$/); markup = !css
  tokens = (FILENAME ~ /(^|\/)(tailwind|theme|tokens|design-tokens)[^\/]*$/) || (FILENAME ~ /(^|\/)_?(globals|variables|tokens|theme|colou?rs)\.(css|scss|sass|less)$/)
  inrule = 0
}
/slop-ignore/ { next }
{
  where = FILENAME ":" FNR; line = $0
  comment = (line ~ /^[ ]*(\/\/|\/\*|\*|<!--)/)
  cl = line; sub(/[ \t]\/\/[^"`]*$/, "", cl)
  # in CSS a colour is read only inside a rule: outside one, a line is a selector, which can spell hex
  if (css) { if (cl ~ /\{/) { while (match(cl, /\{/)) cl = substr(cl, RSTART + 1) } else if (!inrule) cl = "" }
  # a theme or manifest colour belongs to the framework: its value leaves the line before colours are counted
  gsub(/(themeColor|theme_color|background_color)["]?[ \t]*:[ \t]*["][^"]*["]/, "", cl)
  lit = comment ? 0 : colours(cl, where)
  # a colour a framework requires (theme and manifest colours, a generated share or icon image) and a
  # colour that is data (a map whose key is no CSS property, such as the colour of a category) are not drift
  fw = (FILENAME ~ /(^|\/)app\/(.*\/)?(manifest|opengraph-image|twitter-image|icon|apple-icon)\.[a-z]+$/) || (FILENAME ~ /\.webmanifest$|(^|\/)manifest\.json$/)
  datacol = 0
  if (match(line, "^[ \t]*[\"" q "]?[A-Za-z0-9_-]+[\"" q "]?[ \t]*:[ \t]*[\"" q "]#[0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f]+[\"" q "][ \t]*,?[ \t]*$")) {
    k = line; sub("^[ \t]*[\"" q "]?", "", k); sub("[\"" q "]?[ \t]*:.*$", "", k)
    datacol = (tolower(k) !~ /colou?r|background|bg|fill|stroke|shadow|border|outline|accent|caret|tint/)
  }
  if (lit && !tokens && !fw && !datacol && line !~ /--[A-Za-z0-9_-]+[ ]*:/ && line !~ /^[ ]*[$@][A-Za-z0-9_-]+[ ]*:/) hit("design-drift", where, line)
  if (line ~ /(bg|text|from|via|to|border|ring|shadow|fill|stroke)-(indigo|violet|purple)-[0-9]/) hit("violet-accent", where, line)
  if (!comment && oklch_violet(cl)) hit("violet-accent", where, line)
  if (line ~ /bg-clip-text|background-clip:[ ]*text|-webkit-background-clip:[ ]*text/) hit("gradient-text", where, line)
  # a CSS gradient is judged per rule (the clip that makes it gradient text may sit on another line)
  if (!comment && !css && line !~ /bg-clip-text|background-clip:[ ]*text/ && line ~ /(linear|radial|conic)-gradient\(|bg-gradient-to-|bg-linear-|bg-radial|bg-conic/) hit("gradient-surface", where, line)
  if (line ~ /box-shadow:[ ]*0(px)?[ ]+0(px)?[ ]+[0-9][0-9]+px/ || line ~ /shadow-[a-z]+-[0-9]+\/[0-9]+/ || line ~ /drop-shadow-\[0_0_/) hit("neon-glow", where, line)
  if (line ~ /blur-(2xl|3xl)/ || line ~ /filter:[ ]*blur\(([4-9][0-9]|[1-9][0-9][0-9])px\)/) hit("blur-orbs", where, line)
  if (line ~ /backdrop-blur|backdrop-filter:[ ]*blur/) hit("glass-cards", where, line)
  if (!comment) hardshadow(line, where)
  # the faces generators reach for once the default sans is ruled out: the four distinctive names wherever
  # code names them, and the two short ones only where a face is set
  lf = tolower(line)
  if (!comment) {
    if (lf ~ /fraunces|instrument[ _+-]?serif/) hit("fallback-serif", where, line)
    if (lf ~ /space[ _+-]?grotesk|instrument[ _+-]?sans/) hit("fallback-sans", where, line)
    else if (lf ~ /(^|[^a-z])(syne|sora)([^a-z]|$)/ && (lf ~ /font-family|fontfamily|family=|fontsource|next\/font|font-\[|(^|[^a-z.])(syne|sora)\(\{/ || (lf ~ "--font[a-z-]*[\"" q "]?[ ]*:" && lf !~ /--font-(size|weight|style|stretch|feature|variation|optical)/))) hit("fallback-sans", where, line)
  }
  # the pattern is the default sans of a framework as the display face: as body text it is no hit
  # display is the selector of the CSS rule the line is in, or the element or class on the line itself;
  # font-display and display: swap are loading options, not display text
  if (css && line ~ /\{/) { sel = tolower(line); sub(/\{.*/, "", sel); headsel = (sel ~ /(^|[^a-z0-9-])h[1-3]([^a-z0-9]|$)|display|heading|title|hero/) }
  ld = lf; gsub(/font-display[^;]*|display:[ ]*["]?swap["]?/, "", ld)
  if ((line ~ /font-family:[^;]*(Inter|Geist|Roboto)/ || line ~ /(^|[^A-Za-z])(Inter|Geist|Roboto)\(/ || line ~ /fontFamily.*(Inter|Geist|Roboto)/) && (headsel || ld ~ /<h[1-3][ >]|display|heading|title|hero/)) hit("stock-display-face", where, line)
  if (css && line ~ /\}/) headsel = 0
  if (line ~ /uppercase/ && line ~ /tracking-(wide|wider|widest|\[)/) hit("eyebrow-label", where, line)
  if (line ~ /<h[12][ >]/ && line ~ /<(em|i)[ >]|<span[^>]*(text-[a-z]+-[0-9]|font-serif|italic)/) hit("accent-word", where, line)
  if (line ~ /font-mono/ && line !~ /<(code|pre|kbd|samp)[ >]/) hit("mono-costume", where, line)
  if (line ~ /border-[lrt]-([2-9]|\[[2-9]px\])/ && line ~ /rounded/) hit("side-stripe", where, line)
  if (line ~ /<(button|Button)[ >]/ && line ~ /rounded-full/) hit("pill-everything", where, line)
  jsx = view || line ~ /<[A-Za-z][^>]*>|className=/
  if (markup && (line ~ re_ord || (jsx && line ~ re_ordq))) hit("ordinal-numbering", where, line)
  if (markup && line ~ /(^|[^A-Za-z0-9_-])-?(p|px|py|pt|pb|pl|pr|ps|pe|m|mx|my|mt|mb|ml|mr|ms|me|gap|gap-x|gap-y|space-x|space-y|inset|inset-x|inset-y)-\[[0-9.]+px\]/) hit("off-scale-spacing", where, line)
  if (line ~ /\360\237/ && line !~ /^[ ]*(\/\/|\/\*|\*|#)/) hit("emoji-icons", where, line)
  if (line ~ /\342\234\250/) hit("sparkle-ai", where, line)
  if (markup && (line ~ /\302\267[^\302]*\302\267/ || line ~ /\342\206\222[ ]*<\/(a|Link|button)/)) hit("template-punctuation", where, line)
  if (line ~ /marquee/) hit("logo-marquee", where, line)
  if (line ~ /whileInView|IntersectionObserver|data-aos|fadeInUp|fade-in-up|animate-fade|useInView/) hit("reveal-everything", where, line)
  if (line ~ /hover:-translate-y|hover:scale-|hover:shadow-(lg|xl|2xl)/) hit("hover-lift", where, line)
  if (line ~ /animate-bounce|shimmer/) hit("shimmer-bounce", where, line)
  if (line ~ /animate-(pulse|ping)/ && line ~ /rounded-full/) hit("pulse-dot", where, line)
  if (line ~ /prefers-reduced-motion|motion-reduce|motion-safe|useReducedMotion|reducedMotion/) reduced_seen = 1
  if (!anim && (line ~ /@keyframes|animate-[a-z]|(^|[^A-Za-z])transition([^A-Za-z]|$)|framer-motion|whileInView/)) anim = where
  # copy and honesty: text a page shows, so markup files only, and lines that hold text or an attribute
  if (markup && !comment && (line ~ />/ || line ~ /["`]/ || index(line, q))) {
    if (line ~ /(^|[^A-Za-z])(Build|Manage|Grow|Transform|Supercharge|Scale|Streamline) your /) hit("generic-hero", where, line)
    l = tolower(line)
    if (l ~ /(^|[^a-z])(elevate|seamless(ly)?|unlock|supercharge|empower|effortless(ly)?|next-generation|cutting-edge|game-chang(er|ing)|revolutioni[sz]e|leverage|unleash)([^a-z(]|$)/) hit("buzzwords", where, line)
    if (line ~ /No [A-Za-z]+\. No [A-Za-z]+\./ || line ~ re_reb) hit("rebuttal-cadence", where, line)
    if (line !~ /^[ ]*(\/\/|\/\*|\*)/) { t = line; dash[FILENAME] += gsub(/\342\200\224/, "", t) }
    if (l ~ /built with|powered by|never leaves? your/) hit("chat-leak", where, line)
    if (line ~ /Jane Doe|John Doe|Acme|[Ll]orem ipsum/) hit("fake-proof", where, line)
    if (line ~ re_dead) hit("fake-controls", where, line)
    if (line ~ /\{[ ]*(error|err|e)\.message[ ]*\}/ || (jsx && line ~ /(error|err)\.toString\(\)/)) hit("raw-errors", where, line)
  }
  # CSS rules that set two properties a single line cannot show together
  if (css) {
    # the braces in order, so a rule closed and another opened on one line are both seen
    rest = line; gsub(/#\{[^}]*\}/, "", rest)
    while (rest != "") {
      o = index(rest, "{"); c = index(rest, "}")
      if (!o && !c) { if (inrule) props(rest); break }
      if (o && (!c || o < c)) { if (inrule) props(substr(rest, 1, o - 1)); inrule = 1; rstart = where; up = 0; ls = 0; side = 0; rad = 0; grad = ""; clip = 0; rest = substr(rest, o + 1) }
      else { if (inrule) { props(substr(rest, 1, c - 1)); endrule() }; rest = substr(rest, c + 1) }
    }
  }

}
END {
  for (i = 1; i <= nu; i++) {
    k = uk[i]
    if (k ~ /^var:/) { k = substr(k, 5); if (!(k in defs)) continue; k = defs[k] }
    rk[i] = k; kits[k]++
  }
  for (i = 1; i <= nu; i++) if ((i in rk) && kits[rk[i]] >= 6 && !(uw[i] in kitseen)) { kitseen[uw[i]] = 1; hit("hard-shadow-kit", uw[i], ut[i]) }
  for (f in dash) if (dash[f] >= 3) hit("em-dash", f ":0", dash[f] " em dashes in its text")
  if (anim && !reduced && reduced_seen != 1) hit("no-reduced-motion", "-", "animation (first at " anim ") and no reduced-motion rule anywhere")
}
' "${kept[@]}"
