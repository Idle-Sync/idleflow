#!/usr/bin/env bash
# The interface rules a screenshot cannot show, read from a repo's UI source: names of controls,
# input labels and hints, media sizes, typographic characters, focus outlines, zoom, the browser's
# theme, and motion (layout properties animated, ease-in on an entrance, no reduced-motion handling).
#
#   ui-rules-scan.sh [--repo <dir>] [<file>...]
#
# Scans the tracked HTML, JSX, TSX, Vue and Svelte files of the repo (the current directory unless
# --repo), and its stylesheets for the motion rules, or only the files named. Prints one hit per
# line, tab-separated: <rule> <path:line> <what>. Prints nothing when nothing is found. A rule the
# code cannot decide (a value built at run time, a size set by a stylesheet, a label given by a
# component) is left to the reviewer: the scan reports only what the source shows.
#
# A line holding `ui-rules-ignore` is skipped; a file holding `ui-rules-ignore-file` is skipped whole,
# and so is a tracked file missing from the working tree. A reduced-motion rule counts for the whole
# repo only when a stylesheet or a <style> block applies it to `*`; elsewhere it counts for its file.
# Exit 0 when nothing is found, 1 with hits, 2 on a usage error (an unknown option, --repo with no
# folder, or a folder that is not a git repository).
set -euo pipefail
export LC_ALL=C

repo=.
if [ "${1:-}" = --repo ]; then
  [ "$#" -ge 2 ] || { echo "ui-rules-scan: --repo needs a folder" >&2; exit 2; }
  repo="$2"; shift 2
fi
for a in "$@"; do
  case "$a" in -*) echo "ui-rules-scan: unknown option $a" >&2; exit 2 ;; esac
done
cd "$repo" 2>/dev/null || { echo "ui-rules-scan: no folder $repo" >&2; exit 2; }
git rev-parse --git-dir >/dev/null 2>&1 || { echo "ui-rules-scan: $repo is not a git repository; the scan reads its tracked files" >&2; exit 2; }

is_ui_file() {
  case "$1" in
    *node_modules/*|*/dist/*|dist/*|*/build/*|build/*|*/vendor/*|vendor/*|.idleflow/*|*.min.*) return 1 ;;
    *.test.*|*.spec.*|*.stories.*|*__tests__/*|*__mocks__/*|test/*|*/test/*|tests/*|*/tests/*|*fixtures/*|e2e/*|*/e2e/*) return 1 ;;
    *.html|*.htm|*.jsx|*.tsx|*.vue|*.svelte|*.css|*.scss|*.sass|*.less) return 0 ;;
    # server-side templates are markup too
    *.blade.php|*.erb|*.ejs|*.hbs|*.handlebars|*.mustache|*.njk|*.twig|*.liquid|*.html.jinja|*.html.jinja2|*.html.j2|*.cshtml|*.razor|*.eex|*.heex|*.leex|*.jsp|*.gohtml|*.html.tmpl) return 0 ;;
  esac
  return 1
}

files=()
if [ "$#" -gt 0 ]; then
  unread=(); for f in "$@"; do [ -f "$f" ] || continue; if is_ui_file "$f"; then files+=("$f"); else unread+=("$f"); fi; done
  [ "${#unread[@]}" = 0 ] || echo "ui-rules-scan: not a file type it reads, so not scanned: ${unread[*]}" >&2
else
  while IFS= read -r -d '' f; do [ -f "$f" ] && is_ui_file "$f" && files+=("$f"); done < <(git ls-files -z 2>/dev/null)
fi
[ "${#files[@]}" -gt 0 ] || exit 0
skip="$(printf '%s\0' "${files[@]}" | xargs -0 grep -l 'ui-rules-ignore-file' 2>/dev/null || true)"
kept=()
for f in "${files[@]}"; do
  case "
$skip
" in *"
$f
"*) ;; *) kept+=("$f") ;; esac
done
[ "${#kept[@]}" -gt 0 ] || exit 0

# Facts about the whole repo, read even when only some files are scanned: which keyframes start
# invisible (an entrance) or move, whether a stylesheet's reduced-motion rule covers every element, whether the
# browser's theme is set anywhere, and, per file, the ids a label points at and whether it handles
# reduced motion or styles focus-visible.
all=()
while IFS= read -r -d '' f; do [ -f "$f" ] && is_ui_file "$f" && all+=("$f"); done < <(git ls-files -z)
facts="$(mktemp "${TMPDIR:-/tmp}/ui-rules.XXXXXX")"
trap 'rm -f "$facts"' EXIT
[ "${#all[@]}" -eq 0 ] || awk '
function flush(   b, ent, mv) {
  b = kbuf
  ent = (b ~ /(^|[^0-9.])(from|0%)[ \t]*\{[^}]*opacity[ \t]*:[ \t]*0([^.0-9]|$)/)
  mv = (b ~ /(transform|translate|scale|rotate|width|height|top|left|right|bottom|margin|padding|inset)[ \t]*:/)
  printf "kf\t%s\t%d\t%d\n", kname, ent, mv
  if (match(b, /[{; \t](width|height|top|left|right|bottom|max-height|max-width|min-height|min-width|inset|margin(-[a-z]+)?|padding(-[a-z]+)?)[ \t]*:/))
    printf "kl\t%s\t%d\t%s\t%s\n", kfile, kline, kname, substr(b, RSTART + 1, RLENGTH - 2)
  kname = ""
}
function braces(s,   i, c) {
  for (i = 1; i <= length(s); i++) { c = substr(s, i, 1); if (c == "{") { kdepth++; kopen = 1 } else if (c == "}") kdepth-- }
}
# 1 when a selector list in s, the text before a "{" or a line that ends in ",", holds `*`
function selstar(s,   n, seg, i, sel) {
  gsub(/\/\*[^*]*\*\//, "", s)
  n = split(s, seg, "{")
  if (n == 1) return (s ~ /,[ \t]*$/ && s !~ /[;}]/ && s ~ /(^|[ \t,>~+])\*([ \t,:.\[>~+]|$)/)
  for (i = 1; i < n; i++) { sel = seg[i]; sub(/.*[;}]/, "", sel); if (sel ~ /(^|[ \t,>~+])\*([ \t,:.\[>~+]|$)/) return 1 }
  return 0
}
FNR == 1 {
  if (kname != "") flush()
  rmwin = 0; instyle = 0
  css = (FILENAME ~ /\.(css|scss|sass|less)$/); sfc = (FILENAME ~ /\.(html|htm|vue|svelte|blade\.php|erb|ejs|hbs|handlebars|mustache|njk|twig|liquid|html\.jinja|html\.jinja2|html\.j2|cshtml|razor|eex|heex|leex|jsp|gohtml|html\.tmpl)$/)
}
{
  line = $0
  sheet = css || instyle || (sfc && line ~ /<style[ >]/)
  if (sfc) { if (line ~ /<style[ >]/ && line !~ /<\/style>/) instyle = 1; else if (line ~ /<\/style>/) instyle = 0 }
  if (kname != "") { kbuf = kbuf " " line; braces(line); if (kopen && kdepth <= 0) flush() }
  else if (match(line, /@keyframes[ \t]+[A-Za-z0-9_-]+/)) {
    kname = substr(line, RSTART, RLENGTH); sub(/@keyframes[ \t]+/, "", kname)
    kfile = FILENAME; kline = FNR; kdepth = 0; kopen = 0
    kbuf = substr(line, RSTART + RLENGTH); braces(kbuf); if (kopen && kdepth <= 0) flush()
  }
  if (line ~ /prefers-reduced-motion|motion-reduce|motion-safe|useReducedMotion|reducedMotion/) {
    printf "rm\t%s\n", FILENAME
    rmwin = sheet ? 8 : 0; if (sheet && selstar(line)) print "grm"
  }
  else if (rmwin > 0) { rmwin--; if (sheet && selstar(line)) print "grm" }
  if (line ~ /MotionConfig/ && line ~ /reducedMotion/) print "grm"
  if (line ~ /focus-visible/) printf "fv\t%s\n", FILENAME
  if (line ~ /color-scheme|colorScheme/) print "cs"
  if (line ~ /theme-color|themeColor/) print "tc"
  # a stylesheet that sizes img elements by a selector (.strip img, img): which img it reaches is not
  # known line by line, so an img with no size of its own is no hit
  if (sheet && line !~ /<img/ && line ~ /(^|[ \t,>~+])img([ \t]*[,{]|[ \t]*$)/) { imgwin = 8; imgw = 0; imgh = 0 }
  if (imgwin > 0) {
    imgwin--
    if (line ~ /(^|[^-a-z])width[ \t]*:/) imgw = 1
    if (line ~ /(^|[^-a-z])height[ \t]*:/ && line !~ /height[ \t]*:[ \t]*auto/) imgh = 1
    if (line ~ /aspect-ratio/ || (imgw && imgh)) { print "imgcss"; imgwin = 0 }
    if (line ~ /\}/) imgwin = 0
  }
  if (line ~ /<head[ >]|<svelte:head|name=["'"'"']viewport["'"'"']|export const (viewport|metadata)/) printf "head\t%s\t%d\n", FILENAME, FNR
  s = line
  while (match(s, /(for|htmlFor)=["'"'"'{]+[A-Za-z0-9_:.-]+["'"'"'}]/)) {
    v = substr(s, RSTART, RLENGTH); s = substr(s, RSTART + RLENGTH)
    sub(/^[A-Za-z]+=["'"'"'{]+/, "", v); sub(/["'"'"'}]+$/, "", v)
    printf "for\t%s\t%s\n", FILENAME, v
  }
}
END { if (kname != "") flush() }
' "${all[@]}" > "$facts"

awk -v facts="$facts" -v q="'" '
BEGIN {
  while ((getline l < facts) > 0) {
    n = split(l, p, "\t")
    if (p[1] == "kf") { entr[p[2]] = p[3]; moves[p[2]] = p[4] }
    else if (p[1] == "kl") { kl[++nkl] = l }
    else if (p[1] == "rm") rmfile[p[2]] = 1
    else if (p[1] == "grm") grm = 1
    else if (p[1] == "fv") fvfile[p[2]] = 1
    else if (p[1] == "cs") cs = 1
    else if (p[1] == "tc") tc = 1
    else if (p[1] == "imgcss") imgcss = 1
    else if (p[1] == "head") { if (!(p[2] in headat)) headat[p[2]] = p[3] }
    else if (p[1] == "for") forid[p[2] SUBSEP p[3]] = 1
  }
  close(facts)
  layout = "(width|height|top|left|right|bottom|max-height|max-width|min-height|min-width|inset|margin(-[a-z]+)?|padding(-[a-z]+)?)"
}
function hit(rule, where, what) { printf "%s\t%s\t%s\n", rule, where, what; hits++ }
# the index of the ">" that closes the tag opening at s[1], or 0 while it is still open
function tagend(s,   i, n, c, qq, d) {
  n = length(s); qq = ""; d = 0
  for (i = 2; i <= n; i++) {
    c = substr(s, i, 1)
    if (qq != "") { if (c == qq) qq = ""; continue }
    if (c == "\"" || c == q || c == "`") qq = c
    else if (c == "{") d++
    else if (c == "}") d--
    else if (c == ">" && d <= 0) return i
  }
  return 0
}
function has(tag, name) { return tag ~ ("[ \t:]" name "[ \t]*=") }
# a literal attribute value, "{}" when it is computed, "" when the attribute is absent
function val(tag, name,   s, c, e) {
  if (!match(tag, "[ \t]" name "[ \t]*=[ \t]*")) return ""
  s = substr(tag, RSTART + RLENGTH); c = substr(s, 1, 1)
  if (c == "{") { s = substr(s, 2); c = substr(s, 1, 1); if (c != "\"" && c != q) return "{}" }
  if (c != "\"" && c != q) return "{}"
  s = substr(s, 2); e = index(s, c); if (!e) return "{}"
  return substr(s, 1, e - 1)
}
# attributes a template adds when it renders (a splat, an output tag, a tag helper) may carry what is checked
function spread(tag) { return tag ~ /\{\.\.\.|v-bind=|\$\$restProps|\$attrs|\{\{|\{%|<%|\{@|asp-for=/ }
function voidtag(t, ln,   nm, ty, id, v, k, where) {
  where = FILENAME ":" ln
  match(t, /^<[a-z]+/); nm = substr(t, 2, RLENGTH - 1)
  if (nm == "meta") {
    if (t ~ /name=["'"'"']viewport["'"'"']/ && t ~ /user-scalable[ \t]*=[ \t]*(no|0)|maximum-scale[ \t]*=[ \t]*1(\.0*)?([^0-9.]|$)/) hit("viewport-zoom", where, "the viewport meta stops pinch zoom")
    return
  }
  if (nm == "img" || nm == "video" || nm == "iframe") {
    if (spread(t) || has(t, "class") || has(t, "className") || has(t, "style") || t ~ /aspect/ || (nm == "img" && imgcss)) return
    if (!(has(t, "width") && has(t, "height"))) hit("media-size", where, "<" nm "> with no width and height or aspect-ratio, so the layout shifts when it loads")
    return
  }
  ty = tolower(val(t, "type"))
  if (ty == "hidden" || ty == "submit" || ty == "button" || ty == "reset" || ty == "image" || ty == "{}") return
  if (spread(t)) return
  if (!(t ~ /aria-label|[ \t:]title[ \t]*=|[ \t]label[ \t]*=/) && !labelled[ln]) {
    id = val(t, "id")
    if (id == "") hit("input-label", where, "<" nm "> with no label")
    else if (id != "{}" && !((FILENAME SUBSEP id) in forid)) hit("input-label", where, "<" nm " id=\"" id "\"> and no label points at it")
  }
  if (nm != "input") return
  if (ty ~ /^(checkbox|radio|file|range|color|date|time|number|search)$/) return
  v = val(t, "name"); if (v == "" || v == "{}") v = val(t, "id")
  if (v == "" || v == "{}") return
  v = tolower(v); gsub(/[-_ .]/, "", v); k = ""
  if (v ~ /e?mail/) k = "email"
  else if (v ~ /password|passwd|pwd/) k = "password"
  else if (v ~ /phone|mobile|^tel$|telephone/) k = "tel"
  else if (v ~ /^(name|fullname|firstname|lastname|givenname|familyname|surname|username)$/) k = "name"
  else if (v ~ /address|street|postcode|postalcode|zipcode|^zip$|^city$|^country$/) k = "address"
  if (k == "") return
  if ((k == "email" || k == "password" || k == "tel") && (ty == "" || ty == "text")) hit("input-type", where, "an input for " k " with type=\"" (ty == "" ? "text" : ty) "\"")
  if (!has(t, "autocomplete") && !has(t, "autoComplete")) hit("input-autocomplete", where, "an input for " k " with no autocomplete hint")
}
function element(open, inner, nm, ln,   s) {
  if (open ~ /aria-label|[ \t:]title[ \t]*=/ || spread(open)) return
  if (inner !~ /</ || inner ~ /[{]|<slot|<title|alt=["'"'"'][^"'"'"']|alt=\{/) return
  s = inner; gsub(/<[^>]*>/, "", s); gsub(/[ \t]/, "", s)
  if (s == "") hit("icon-control", FILENAME ":" ln, "<" nm "> holding only an icon, with no accessible name")
}
function scanvoid(s, ln,   t, e) {
  while (match(s, /<(input|textarea|select|img|video|iframe|meta)([ \t\/>]|$)/)) {
    t = substr(s, RSTART); e = tagend(t)
    if (!e) { pv = t; pvl = ln; pvn = 0; return }
    voidtag(substr(t, 1, e), ln); s = substr(t, e + 1)
  }
}
# a button or link from its opening tag to its closing one; 0 while it is still open
function container(t, ln,   e, nm, c) {
  match(t, /^<[A-Za-z]+/); nm = substr(t, 2, RLENGTH - 1)
  e = tagend(t); if (!e) return 0
  if (substr(t, e - 1, 1) == "/") return e
  c = index(substr(t, e + 1), "</" nm ">"); if (!c) return 0
  element(substr(t, 1, e), substr(t, e + 1, c - 1), nm, ln)
  return e + c + length(nm) + 2
}
function scancont(s, ln,   t, e) {
  while (match(s, /<(button|Button|a|Link)([ \t>]|$)/)) {
    t = substr(s, RSTART); e = container(t, ln)
    if (!e) { pc = t; pcl = ln; pcn = 0; return }
    s = substr(t, e + 1)
  }
}
FNR == 1 {
  css = (FILENAME ~ /\.(css|scss|sass|less)$/); sfc = (FILENAME ~ /\.(html|htm|vue|svelte|blade\.php|erb|ejs|hbs|handlebars|mustache|njk|twig|liquid|html\.jinja|html\.jinja2|html\.j2|cshtml|razor|eex|heex|leex|jsp|gohtml|html\.tmpl)$/)
  inscript = 0; instyle = 0; ldepth = 0; pv = ""; pc = ""; animated = 0; split("", labelled)
  scanned[FILENAME] = 1
  if (FILENAME in headat && !headwhere) headwhere = FILENAME ":" headat[FILENAME]
}
/ui-rules-ignore/ { next }
{
  line = $0; ln = FNR; where = FILENAME ":" ln
  comment = (line ~ /^[ \t]*(\/\/|\/\*|\*|<!--)/)
  markup = !css && !(sfc && (inscript || instyle))
  if (sfc) {
    if (line ~ /<script[ >]/ && line !~ /<\/script>/) inscript = 1; else if (line ~ /<\/script>/) inscript = 0
    if (line ~ /<style[ >]/ && line !~ /<\/style>/) instyle = 1; else if (line ~ /<\/style>/) instyle = 0
  }
  if (comment) next

  # motion: layout properties animated
  s = line
  if (match(s, /(^|[^-A-Za-z])transition(-property)?[ \t]*:[ \t]*[^;}]*/) || match(s, /transitionProperty[ \t]*:[ \t]*[^;},]*/)) {
    tv = substr(s, RSTART, RLENGTH); sub(/^[^:]*:[ \t]*/, "", tv); gsub(/["'"'"'`]/, "", tv)
    if (tv ~ ("(^|[ ,])" layout "([ ,]|$)")) hit("layout-motion", where, "a transition of a layout property: " tv)
  }
  if (match(line, /transition-\[[a-z,_-]*/)) { t = substr(line, RSTART + 12, RLENGTH - 12); tv = "transition-[" t "]"; gsub(/_/, ",", t); if (("," t ",") ~ ("," layout ",")) hit("layout-motion", where, "a transition of a layout property: " tv) }
  if (line ~ /(animate|initial|exit|whileHover|whileTap|whileInView)=\{\{/ && match(line, /(animate|exit|whileHover|whileTap|whileInView)=\{\{[^}]*(width|height|top|left|margin[A-Za-z]*|padding[A-Za-z]*)[ \t]*:/)) hit("layout-motion", where, "an animation of a layout property")
  # motion: ease-in on an entrance
  if (line ~ /enter(Active)?=["'"'"'][^"'"'"']*ease-in([^-a-z]|["'"'"']|$)/ || (line ~ /animate-in/ && line ~ /(^|[ "'"'"'`:])ease-in([ "'"'"'`]|$)/) || (line ~ /initial=/ && line ~ /ease[ \t]*:[ \t]*["'"'"']easeIn["'"'"']/)) hit("ease-in-entrance", where, "an entrance that eases in")
  else if (match(line, /(^|[^-A-Za-z])animation[ \t]*:[^;}]*/)) {
    tv = substr(line, RSTART, RLENGTH); sub(/^[^:]*:[ \t]*/, "", tv); gsub(/["'"'"'`]/, "", tv)
    if (tv ~ /ease-in([^-a-z]|$)/) { k = split(tv, w, /[ ,]+/); for (i = 1; i <= k; i++) if (entr[w[i]] == 1) { hit("ease-in-entrance", where, "the entrance " w[i] " eases in"); break } }
  }
  # motion: does this line move something
  if (!animated) {
    mv = 0
    if (match(line, /(^|[^-A-Za-z])transition[ \t]*:[ \t]*[^;}]*/)) {
      tv = substr(line, RSTART, RLENGTH); sub(/^[^:]*:[ \t]*/, "", tv); gsub(/["'"'"'`]/, "", tv)
      if (tv ~ /^[.0-9]/ || tv ~ ("(^|[ ,])(all|transform|translate|scale|rotate|" layout ")([ ,]|$)")) mv = 1
    }
    if (match(line, /(^|[^-A-Za-z])animation(-name)?[ \t]*:[^;}]*/)) {
      tv = substr(line, RSTART, RLENGTH); sub(/^[^:]*:[ \t]*/, "", tv); gsub(/["'"'"'`]/, "", tv)
      k = split(tv, w, /[ ,]+/); for (i = 1; i <= k; i++) if (moves[w[i]] == 1) mv = 1
    }
    if (line ~ /(^|[ "'"'"'`:])(transition-all|transition-transform|animate-(spin|bounce|ping|in|out)|slide-in-from|zoom-in)([ "'"'"'`]|$)/) mv = 1
    if (line ~ /class/ && line ~ /(^|[ "'"'"'`:])transition([ "'"'"'`]|$)/ && line ~ /(^|[ "'"'"'`:])-?(transform|translate-[xy]-|scale-|scale-[xy]-|rotate-|skew-[xy]-)/) mv = 1
    if (line ~ /<motion\.|\.animate\(/) mv = 1
    if (mv) {
      animated = 1
      if (!grm && !(FILENAME in rmfile)) hit("reduced-motion", where, "this file moves things and has no reduced-motion handling")
    }
  }
  # focus outline removed with no focus-visible style in the file
  if (!(FILENAME in fvfile) && (line ~ /outline(-style)?[ \t]*:[ \t]*["'"'"']?(none|0)([ \t;}!"'"'"',]|$)/ || line ~ /(^|[ "'"'"'`:])outline-none([ "'"'"'`]|$)/)) hit("focus-outline", where, "the focus outline is removed and the file styles no focus-visible state")
  if (line ~ /userScalable[ \t]*:[ \t]*false|maximumScale[ \t]*:[ \t]*1([^0-9.]|$)/) hit("viewport-zoom", where, "the viewport stops pinch zoom")

  if (!markup) next
  # tags that may span lines
  if (line ~ /<(label|Label)([ \t>]|$)/) labelled[ln] = 1
  if (ldepth > 0) labelled[ln] = 1
  t = line; ldepth += gsub(/<(label|Label)([ \t>]|$)/, "", t); ldepth -= gsub(/<\/(label|Label)>/, "", t); if (ldepth < 0) ldepth = 0
  if (pv != "") {
    pv = pv " " line; e = tagend(pv)
    if (e) { voidtag(substr(pv, 1, e), pvl); r = substr(pv, e + 1); pv = ""; scanvoid(r, ln) }
    else if (++pvn > 30) pv = ""
  } else scanvoid(line, ln)
  if (pc != "") {
    pc = pc " " line; e = container(pc, pcl)
    if (e) { r = substr(pc, e + 1); pc = ""; scancont(r, ln) }
    else if (++pcn > 20) pc = ""
  } else scancont(line, ln)
  # visible text: straight quotes and three dots
  if (line !~ /<(code|pre|kbd|samp)[ >]/) {
    s = line; done = 0
    while (!done && match(s, /[^ =-]>[^<>{}]*<[\/A-Za-z]/)) {
      seg = substr(s, RSTART + 2, RLENGTH - 4); s = substr(s, RSTART + RLENGTH - 1)
      # a segment that is a template call, not text, is skipped
      if (seg !~ /[A-Za-z]/ || seg ~ /=|;|&&|\|\||`/ || seg ~ /^[ \t]*@/) continue
      if (seg ~ /\.\.\./) { hit("typography", where, "three dots where an ellipsis belongs"); done = 1 }
      else if (seg ~ /["'"'"']/) { hit("typography", where, "a straight quote where a typographic one belongs"); done = 1 }
    }
    if (!done && line ~ /(placeholder|title|alt|aria-label|label)=["'"'"'][^"'"'"']*\.\.\./) hit("typography", where, "three dots where an ellipsis belongs")
  }
}
END {
  for (i = 1; i <= nkl; i++) { split(kl[i], p, "\t"); if (p[2] in scanned) { printf "layout-motion\t%s:%s\tthe keyframes %s animate %s\n", p[2], p[3], p[4], p[5]; hits++ } }
  if (headwhere != "") {
    if (!cs) hit("color-scheme", headwhere, "no color-scheme anywhere, so the browser UI and form controls ignore the theme")
    if (!tc) hit("theme-color", headwhere, "no theme-color meta, so the browser UI keeps its own colour")
  }
  exit (hits > 0)
}
' "${kept[@]}"
