//! Contributor Markdown as safe HTML (REQ-579). Mirrors checker/src/render.ts, which runs `remark-parse`, `remark-gfm`,
//! `remark-rehype` (raw HTML is dropped), `rehype-sanitize`, its own `rel` rule and `rehype-stringify`.
//!
//! The `markdown` crate parses: it is the same author's port of the parser behind remark. The rest follows the
//! JavaScript packages at the pinned versions, for the nodes that Markdown can make.
use crate::{js, util::{Error, Res}};
use markdown::{ParseOptions, mdast::{self, AlignKind}};
use std::{collections::HashMap, sync::{Arc, LazyLock}};

enum Node {
    Text(String),
    Element(Element),
}

struct Element {
    tag: String,
    /// By attribute name, in the order they were set.
    attributes: Vec<(&'static str, Attribute)>,
    children: Vec<Node>,
}

enum Attribute {
    /// Present without a value.
    Set,
    Text(String),
    /// A list separated by spaces, such as `class`.
    List(Vec<String>),
}

fn element(tag: impl Into<String>, attributes: Vec<(&'static str, Attribute)>, children: Vec<Node>) -> Element {
    Element { tag: tag.into(), attributes, children }
}
fn text(s: impl Into<String>) -> Node {
    Node::Text(s.into())
}
fn one_class(name: &str) -> (&'static str, Attribute) {
    ("class", Attribute::List(vec![name.to_owned()]))
}

/// Render untrusted Markdown to safe HTML. Never use for trusted templates; those are Astro components.
///
/// It fails for some odd nestings of lists (4 of 10,000 random texts, none of 38,000 real ones), where the crate panics.
pub fn render_markdown(md: &str) -> Res<String> {
    // CommonMark replaces NUL; the crate does not. Without MDX, every text is valid Markdown.
    let md = md.replace('\0', "\u{fffd}");
    let parsed = std::panic::catch_unwind(|| markdown::to_mdast(&md, &ParseOptions::gfm()));
    let Ok(Ok(mut tree)) = parsed else { return Err(Error::Internal("markdown: the parser failed".into())) };
    if too_deep(&tree) {
        dismantle(tree);
        return Err(Error::Internal("markdown: nested too deeply".into()));
    }
    adjust(&mut tree);
    (0..LITERALS.len()).for_each(|i| link_literals(&mut tree, i));
    let mut out = String::with_capacity(md.len() + md.len() / 4);
    write_all(&sanitize(to_html_tree(&tree)), &mut out);
    Ok(out)
}

/// Every step below calls itself for each level, and so does dropping the tree. A stack overflow would end the server, so a text
/// that nests deeper is refused. JavaScript has a limit of its own. The server's threads have 16 MiB.
const MAX_DEPTH: usize = 2_000;

fn too_deep(tree: &mdast::Node) -> bool {
    let mut rest = vec![(tree, 0)];
    while let Some((n, depth)) = rest.pop() {
        if depth > MAX_DEPTH {
            return true;
        }
        rest.extend(n.children().into_iter().flatten().map(|c| (c, depth + 1)));
    }
    false
}

/// Drops a tree without a call per level.
fn dismantle(tree: mdast::Node) {
    let mut rest = vec![tree];
    while let Some(mut n) = rest.pop() {
        if let Some(children) = n.children_mut() {
            rest.append(children);
        }
    }
}

// ---- where the crate and micromark differ ------------------------------------------------------------------------------------

/// A blank line between two blocks.
fn apart(a: &mdast::Node, b: &mdast::Node) -> bool {
    matches!((last_line(a), b.position()), (Some(a), Some(b)) if b.start.line > a + 1)
}

/// The position of a list or an item can take in blank lines after it: where their last block ends counts.
fn last_line(n: &mdast::Node) -> Option<usize> {
    match n {
        mdast::Node::List(l) => last_line(l.children.last()?),
        mdast::Node::ListItem(i) => i.children.last().map_or_else(|| Some(i.position.as_ref()?.start.line), last_line),
        n => Some(n.position()?.end.line),
    }
}

/// Gives the tree what `mdast-util-from-markdown` gives: an item is loose only when a blank line parts two of its own blocks, and
/// of `mailto:a@b.c` and `xmpp:a@b.c/d` only the address is a link.
fn adjust(node: &mut mdast::Node) {
    match node {
        mdast::Node::List(l) => l.spread = l.children.windows(2).any(|w| apart(&w[0], &w[1])),
        mdast::Node::ListItem(i) => i.spread = i.children.windows(2).any(|w| apart(&w[0], &w[1])),
        _ => {}
    }
    let Some(children) = node.children_mut() else { return };
    let mut i = 0;
    while i < children.len() {
        if let mdast::Node::Link(l) = &children[i] && let [mdast::Node::Text(t)] = l.children.as_slice()
            // `<mailto:a@b.c>` is longer than its text.
            && l.position.as_ref().is_some_and(|p| p.end.offset - p.start.offset == t.value.len())
            && let Some(parts) = scheme_address(&t.value) {
            let n = parts.len();
            children.splice(i..=i, parts);
            i += n;
            continue;
        }
        adjust(&mut children[i]);
        i += 1;
    }
    // One text where two meet.
    children.dedup_by(|b, a| match (a, b) {
        (mdast::Node::Text(a), mdast::Node::Text(b)) => { a.value += &b.value; true }
        _ => false,
    });
}

/// The scheme, the linked address and the rest of `mailto:` or `xmpp:` with an address.
fn scheme_address(s: &str) -> Option<Vec<mdast::Node>> {
    let (scheme, rest) = s.split_at(s.find(':')? + 1);
    if scheme != "mailto:" && scheme != "xmpp:" {
        return None;
    }
    let (address, resource) = rest.split_at(rest.find('/').unwrap_or(rest.len()));
    let mut out = vec![plain(scheme), link(format!("mailto:{address}"), address)];
    if !resource.is_empty() {
        out.push(plain(resource));
    }
    Some(out)
}

// ---- mdast-util-gfm-autolink-literal: addresses that the tokenizer did not link --------------------------------------------

type Found = Option<Vec<mdast::Node>>;
type Finder = fn(&str, &Groups) -> Found;
/// The groups of a match, by position in the text.
type Groups = Vec<Option<std::ops::Range<usize>>>;

static LITERALS: LazyLock<[(Arc<js::Regex>, Finder); 4]> = LazyLock::new(|| {
    let re = |p: &str, flags: &str| js::regex(p, flags).unwrap();
    [
        (re(r"(?<![\da-z])(https?:\/\/|www(?=\.))([\w-]*\.[\w\-.]*)([^\t\n\r ]*)", "i"), find_url as Finder),
        (re(r"(?<![\w+\-.@])xmpp:([\w+\-.]+)@([\w-]+(?:\.[\w-]+)+)", ""), find_scheme_address),
        (re(r"(?<![\w+\-.@])mailto:([\w+\-.]+)@([\w-]+(?:\.[\w-]+)+)", ""), find_scheme_address),
        (re(r"(?<![\w+\-.]|(?:^|[^\d@A-Za-z])(?:mailto|xmpp):)([\w+\-.]+)@([\w-]+(?:\.[\w-]+)+)", ""), find_email),
    ]
});

/// `findAndReplace` with one pattern, outside links.
fn link_literals(node: &mut mdast::Node, literal: usize) {
    if matches!(node, mdast::Node::Link(_) | mdast::Node::LinkReference(_)) {
        return;
    }
    let Some(children) = node.children_mut() else { return };
    let mut i = 0;
    while i < children.len() {
        let mdast::Node::Text(t) = &children[i] else {
            link_literals(&mut children[i], literal);
            i += 1;
            continue;
        };
        let nodes = replaced(&t.value, literal).unwrap_or_default();
        if nodes.is_empty() {
            i += 1;
        } else {
            let n = nodes.len();
            children.splice(i..=i, nodes);
            i += n;
        }
    }
}

/// The nodes that take the place of a text; None when nothing in it is replaced.
fn replaced(value: &str, literal: usize) -> Option<Vec<mdast::Node>> {
    let (re, find) = &LITERALS[literal];
    let mut nodes: Vec<mdast::Node> = vec![];
    let mut add = |n: mdast::Node| match (nodes.last_mut(), n) {
        (Some(mdast::Node::Text(last)), mdast::Node::Text(t)) => last.value += &t.value,
        (_, n) => nodes.push(n),
    };
    let (mut start, mut from, mut change) = (0, 0, false);
    while let Some(m) = re.find_from(value, from) {
        let groups: Groups = (0..=4).map(|i| if i <= m.captures.len() { m.group(i) } else { None }).collect();
        match find(value, &groups) {
            Some(found) => {
                if start != m.start() {
                    add(plain(&value[start..m.start()]));
                }
                found.into_iter().for_each(&mut add);
                (start, from, change) = (m.end(), m.end(), true);
            }
            None => from = m.start() + value[m.start()..].chars().next().map_or(1, char::len_utf8),
        }
    }
    if start < value.len() {
        add(plain(&value[start..]));
    }
    change.then_some(nodes)
}

fn plain(s: &str) -> mdast::Node {
    mdast::Node::Text(mdast::Text { value: s.to_owned(), position: None })
}
fn link(url: String, label: &str) -> mdast::Node {
    mdast::Node::Link(mdast::Link { children: vec![plain(label)], position: None, url, title: None })
}

fn find_url(s: &str, g: &Groups) -> Found {
    static PUNCTUATION: LazyLock<Arc<js::Regex>> = LazyLock::new(|| js::regex(r"^[\p{P}\p{S}]", "u").unwrap());
    let group = |i: usize| g[i].clone().map_or("", |r| &s[r]);
    // `charCodeAt` sees half of a character above U+FFFF, which is no punctuation.
    let punctuation = |c: char| c.len_utf16() == 1 && PUNCTUATION.find(c.encode_utf8(&mut [0; 4])).is_some();
    let before = s[..g[0].clone()?.start].chars().next_back();
    if before.is_some_and(|c| !js::is_space(c) && !punctuation(c)) {
        return None;
    }
    let (mut protocol, mut domain, mut prefix) = (group(1), group(2).to_owned(), "");
    if protocol.starts_with(['w', 'W']) {
        domain.insert_str(0, protocol);
        (protocol, prefix) = ("", "http://");
    }
    if domain.chars().next().is_some_and(punctuation) || !is_correct_domain(&domain) {
        return None;
    }
    let whole = domain + group(3);
    let (url, trail) = split_url(&whole);
    let url = format!("{protocol}{url}");
    let mut out = vec![link(format!("{prefix}{url}"), &url)];
    if !trail.is_empty() {
        out.push(plain(trail));
    }
    Some(out)
}

fn bad_label(label: &str) -> bool {
    label.ends_with(|c: char| c.is_ascii_digit() || c == '-' || c == '_')
}

fn find_email(s: &str, g: &Groups) -> Found {
    let address = &s[g[0].clone()?];
    (!bad_label(&s[g[2].clone()?])).then(|| vec![link(format!("mailto:{address}"), address)])
}

/// After a scheme. Where this pattern finds an address, micromark has linked it before: without the scheme.
fn find_scheme_address(s: &str, g: &Groups) -> Found {
    if bad_label(&s[g[2].clone()?]) { None } else { scheme_address(&s[g[0].clone()?]) }
}

fn is_correct_domain(domain: &str) -> bool {
    let parts: Vec<&str> = domain.split('.').collect();
    parts.len() >= 2 && parts[parts.len() - 2..].iter().all(|p| p.is_empty() || (!p.contains('_') && p.contains(|c: char| c.is_ascii_alphanumeric())))
}

/// The address, and the punctuation after it that does not belong to it.
fn split_url(url: &str) -> (&str, &str) {
    let mut end = url.trim_end_matches(['!', '"', '&', '\'', ')', ',', '.', ':', ';', '<', '>', '?', ']', '}']).len();
    let open = url[..end].matches('(').count();
    let mut closed = url[..end].matches(')').count();
    while let Some(i) = url[end..].find(')').filter(|_| open > closed) {
        end += i + 1;
        closed += 1;
    }
    url.split_at(end)
}

// ---- mdast-util-to-hast ----------------------------------------------------------------------------------------------------

struct State<'a> {
    definitions: HashMap<String, &'a mdast::Definition>,
    footnotes: HashMap<String, &'a mdast::FootnoteDefinition>,
    /// Footnotes in the order of their first call, and the number of calls.
    called: Vec<(String, usize)>,
}

fn to_html_tree(tree: &mdast::Node) -> Vec<Node> {
    fn collect<'a>(n: &'a mdast::Node, s: &mut State<'a>) {
        match n {
            mdast::Node::Definition(d) => drop(s.definitions.entry(d.identifier.to_uppercase()).or_insert(d)),
            mdast::Node::FootnoteDefinition(d) => drop(s.footnotes.entry(d.identifier.to_uppercase()).or_insert(d)),
            _ => {}
        }
        n.children().into_iter().flatten().for_each(|c| collect(c, s));
    }
    let mut s = State { definitions: HashMap::new(), footnotes: HashMap::new(), called: vec![] };
    collect(tree, &mut s);
    let content = s.all(tree);
    let mut out = wrap(content, false);
    if let Some(section) = s.footer() {
        out.extend([text("\n"), section]);
    }
    out
}

/// Line breaks between the nodes, and with `loose` also around them.
fn wrap(nodes: Vec<Node>, loose: bool) -> Vec<Node> {
    let mut out = Vec::with_capacity(nodes.len() * 2 + 1);
    let any = !nodes.is_empty();
    if loose {
        out.push(text("\n"));
    }
    for (i, n) in nodes.into_iter().enumerate() {
        if i > 0 {
            out.push(text("\n"));
        }
        out.push(n);
    }
    if loose && any {
        out.push(text("\n"));
    }
    out
}

/// `normalizeUri`: percent-encodes what a URL may not hold. An escape is kept; its two characters may be any letters.
fn normalize_uri(s: &str) -> String {
    let b = s.as_bytes();
    let alphanumeric = |i: usize| b.get(i).is_some_and(u8::is_ascii_alphanumeric);
    b.iter().enumerate().fold(String::with_capacity(b.len()), |mut out, (i, c)| {
        // `/[!#$&-;=?-Z_a-z~]/`
        if matches!(c, b'!' | b'#' | b'$' | b'&'..=b';' | b'=' | b'?'..=b'Z' | b'_' | b'a'..=b'z' | b'~') || (*c == b'%' && alphanumeric(i + 1) && alphanumeric(i + 2)) {
            out.push(*c as char);
        } else {
            out.push_str(&format!("%{c:02X}"));
        }
        out
    })
}

fn trim_lines(s: &str) -> String {
    let blank = |c| c == ' ' || c == '\t';
    let mut out = String::with_capacity(s.len());
    let (mut rest, mut first) = (s, true);
    loop {
        let end = rest.find(['\r', '\n']);
        let line = &rest[..end.unwrap_or(rest.len())];
        let line = if first { line } else { line.trim_start_matches(blank) };
        out.push_str(if end.is_some() { line.trim_end_matches(blank) } else { line });
        let Some(end) = end else { return out };
        let n = if rest[end..].starts_with("\r\n") { 2 } else { 1 };
        out.push_str(&rest[end..end + n]);
        (rest, first) = (&rest[end + n..], end + n == 0);
    }
}

fn trim_text_start(n: &mut Node) {
    if let Node::Text(t) = n {
        *t = t.trim_start_matches([' ', '\t']).to_owned();
    }
}

impl<'a> State<'a> {
    fn all(&mut self, parent: &'a mdast::Node) -> Vec<Node> {
        self.list(parent.children().map_or(&[], Vec::as_slice), parent)
    }

    fn list(&mut self, children: &'a [mdast::Node], parent: &'a mdast::Node) -> Vec<Node> {
        let mut out = vec![];
        for (i, child) in children.iter().enumerate() {
            let mut made = self.one(child, parent);
            // Text after a hard break starts without spaces.
            if i > 0 && matches!(children[i - 1], mdast::Node::Break(_)) && let [only] = made.as_mut_slice() {
                match only {
                    Node::Element(e) => e.children.first_mut().into_iter().for_each(trim_text_start),
                    n => trim_text_start(n),
                }
            }
            out.append(&mut made);
        }
        out
    }

    fn one(&mut self, n: &'a mdast::Node, parent: &'a mdast::Node) -> Vec<Node> {
        let tag = match n {
            mdast::Node::Text(t) => return vec![text(trim_lines(&t.value))],
            mdast::Node::Break(_) => return vec![Node::Element(element("br", vec![], vec![])), text("\n")],
            mdast::Node::Paragraph(_) => "p",
            mdast::Node::Emphasis(_) => "em",
            mdast::Node::Strong(_) => "strong",
            mdast::Node::Delete(_) => "del",
            mdast::Node::ThematicBreak(_) => "hr",
            mdast::Node::Heading(h) => ["h1", "h2", "h3", "h4", "h5", "h6"][usize::from(h.depth.clamp(1, 6)) - 1],
            mdast::Node::Blockquote(_) => return vec![Node::Element(element("blockquote", vec![], wrap(self.all(n), true)))],
            mdast::Node::InlineCode(c) => {
                let value = c.value.replace("\r\n", " ").replace(['\r', '\n'], " ");
                return vec![Node::Element(element("code", vec![], vec![text(value)]))];
            }
            mdast::Node::Code(c) => {
                let value = if c.value.is_empty() { String::new() } else { format!("{}\n", c.value) };
                let class = c.lang.as_deref().filter(|l| !l.is_empty()).map(|l| one_class(&format!("language-{}", l.split(js::is_space).next().unwrap_or(""))));
                let code = element("code", class.into_iter().collect(), vec![text(value)]);
                return vec![Node::Element(element("pre", vec![], vec![Node::Element(code)]))];
            }
            mdast::Node::Link(l) => return vec![self.anchor(n, &l.url, l.title.as_ref())],
            mdast::Node::LinkReference(l) => {
                // The parser makes a reference only when its definition exists.
                let Some(d) = self.definitions.get(&l.identifier.to_uppercase()).copied() else { return self.all(n) };
                return vec![self.anchor(n, &d.url, d.title.as_ref())];
            }
            // Sanitizing drops images, so their attributes do not matter.
            mdast::Node::Image(_) | mdast::Node::ImageReference(_) => "img",
            mdast::Node::FootnoteReference(r) => return vec![self.footnote_call(&r.identifier)],
            mdast::Node::List(l) => return vec![self.items(n, l)],
            mdast::Node::ListItem(i) => return vec![self.item(n, i, parent)],
            mdast::Node::Table(t) => return vec![self.table(t)],
            // Raw HTML is dropped, and definitions are no content.
            _ => return vec![],
        };
        vec![Node::Element(element(tag, vec![], self.all(n)))]
    }

    fn anchor(&mut self, n: &'a mdast::Node, url: &str, title: Option<&String>) -> Node {
        let href = ("href", Attribute::Text(normalize_uri(url)));
        let attributes = std::iter::once(href).chain(title.map(|t| ("title", Attribute::Text(t.clone())))).collect();
        Node::Element(element("a", attributes, self.all(n)))
    }

    fn items(&mut self, n: &'a mdast::Node, l: &mdast::List) -> Node {
        let items = self.all(n);
        let mut attributes = vec![];
        if let Some(start) = l.start.filter(|s| *s != 1) {
            attributes.push(("start", Attribute::Text(start.to_string())));
        }
        if items.iter().any(|i| matches!(i, Node::Element(e) if e.attributes.iter().any(|a| a.0 == "class"))) {
            attributes.push(one_class("contains-task-list"));
        }
        Node::Element(element(if l.ordered { "ol" } else { "ul" }, attributes, wrap(items, true)))
    }

    fn item(&mut self, n: &'a mdast::Node, item: &mdast::ListItem, parent: &mdast::Node) -> Node {
        let mut results = self.all(n);
        let loose = match parent {
            mdast::Node::List(l) => l.spread || l.children.iter().any(|c| matches!(c, mdast::Node::ListItem(i) if i.spread)),
            _ => false,
        };
        let paragraph = |n: &Node| matches!(n, Node::Element(e) if e.tag == "p");
        let mut attributes = vec![];
        if item.checked.is_some() {
            if !results.first().is_some_and(paragraph) {
                results.insert(0, Node::Element(element("p", vec![], vec![])));
            }
            if let Some(Node::Element(p)) = results.first_mut() {
                if !p.children.is_empty() {
                    p.children.insert(0, text(" "));
                }
                // Sanitizing drops the check box.
                p.children.insert(0, Node::Element(element("input", vec![], vec![])));
            }
            attributes.push(one_class("task-list-item"));
        }
        let end = results.last().is_some_and(|t| loose || !paragraph(t));
        let mut children = vec![];
        for (i, child) in results.into_iter().enumerate() {
            if loose || i != 0 || !paragraph(&child) {
                children.push(text("\n"));
            }
            match child {
                Node::Element(e) if e.tag == "p" && !loose => children.extend(e.children),
                child => children.push(child),
            }
        }
        if end {
            children.push(text("\n"));
        }
        Node::Element(element("li", attributes, children))
    }

    fn table(&mut self, t: &'a mdast::Table) -> Node {
        let mut rows = vec![];
        for (i, row) in t.children.iter().enumerate() {
            let cells = row.children().map_or(&[][..], Vec::as_slice);
            let cells = t.align.iter().enumerate().map(|(k, align)| {
                let align = match align { AlignKind::Left => Some("left"), AlignKind::Right => Some("right"), AlignKind::Center => Some("center"), AlignKind::None => None };
                let attributes = align.map(|a| ("align", Attribute::Text(a.to_owned()))).into_iter().collect();
                Node::Element(element(if i == 0 { "th" } else { "td" }, attributes, cells.get(k).map(|c| self.all(c)).unwrap_or_default()))
            }).collect();
            rows.push(Node::Element(element("tr", vec![], wrap(cells, true))));
        }
        let body = rows.split_off(rows.len().min(1));
        let part = |tag: &str, rows| Node::Element(element(tag, vec![], wrap(rows, true)));
        let mut content = vec![];
        if !rows.is_empty() {
            content.push(part("thead", rows));
        }
        if !body.is_empty() {
            content.push(part("tbody", body));
        }
        part("table", content)
    }

    fn footnote_call(&mut self, identifier: &str) -> Node {
        let id = identifier.to_uppercase();
        let safe = normalize_uri(&id.to_lowercase());
        let index = self.called.iter().position(|c| c.0 == id).unwrap_or_else(|| { self.called.push((id, 0)); self.called.len() - 1 });
        self.called[index].1 += 1;
        let again = match self.called[index].1 { 1 => String::new(), n => format!("-{n}") };
        let a = element("a", vec![
            ("href", Attribute::Text(format!("#user-content-fn-{safe}"))), ("id", Attribute::Text(format!("user-content-fnref-{safe}{again}"))),
            ("data-footnote-ref", Attribute::Set), ("aria-describedby", Attribute::List(vec!["footnote-label".into()])),
        ], vec![text((index + 1).to_string())]);
        Node::Element(element("sup", vec![], vec![Node::Element(a)]))
    }

    fn footer(&mut self) -> Option<Node> {
        // A footnote can call others, which then join the list.
        let (mut contents, mut i) = (vec![], 0);
        while i < self.called.len() {
            let definition = self.footnotes.get(&self.called[i].0).copied();
            contents.push(definition.map(|d| self.list(&d.children, &NOWHERE)));
            i += 1;
        }
        let mut items = vec![];
        for (i, content) in contents.into_iter().enumerate() {
            let Some(mut content) = content else { continue };
            let (id, calls) = &self.called[i];
            let safe = normalize_uri(&id.to_lowercase());
            let mut back = vec![];
            for n in 1..=*calls {
                if n > 1 {
                    back.push(text(" "));
                }
                let again = if n > 1 { format!("-{n}") } else { String::new() };
                let mut arrow = vec![text("↩")];
                if n > 1 {
                    arrow.push(Node::Element(element("sup", vec![], vec![text(n.to_string())])));
                }
                back.push(Node::Element(element("a", vec![
                    ("href", Attribute::Text(format!("#user-content-fnref-{safe}{again}"))), ("data-footnote-backref", Attribute::Text(String::new())),
                    ("aria-label", Attribute::Text(format!("Back to reference {}{again}", i + 1))), one_class("data-footnote-backref"),
                ], arrow)));
            }
            match content.last_mut() {
                Some(Node::Element(p)) if p.tag == "p" => {
                    match p.children.last_mut() { Some(Node::Text(t)) => t.push(' '), _ => p.children.push(text(" ")) }
                    p.children.extend(back);
                }
                _ => content.extend(back),
            }
            items.push(Node::Element(element("li", vec![("id", Attribute::Text(format!("user-content-fn-{safe}")))], wrap(content, true))));
        }
        if items.is_empty() {
            return None;
        }
        let label = element("h2", vec![one_class("sr-only"), ("id", Attribute::Text("footnote-label".into()))], vec![text("Footnotes")]);
        let list = element("ol", vec![], wrap(items, true));
        Some(Node::Element(element("section", vec![("data-footnotes", Attribute::Set), one_class("footnotes")], vec![Node::Element(label), text("\n"), Node::Element(list), text("\n")])))
    }
}

/// The parent of what a footnote holds: it is neither a list nor a table.
static NOWHERE: mdast::Node = mdast::Node::Root(mdast::Root { children: vec![], position: None });

// ---- rehype-sanitize, with the schema of render.ts, and the `rel` rule -------------------------------------------------------

/// Only these come out. Of what Markdown can make, the schema drops `img` and `input`, which have no content.
const TAGS: [&str; 27] = [
    "a", "blockquote", "br", "code", "del", "em", "h1", "h2", "h3", "h4", "h5", "h6", "hr", "li", "ol", "p", "pre", "section", "strong", "sup", "table", "tbody", "td", "th", "thead", "tr", "ul",
];
/// `clobberPrefix`: an `id` of contributor text cannot take the place of one of the page.
const PREFIX: &str = "ugc-";

fn sanitize(nodes: Vec<Node>) -> Vec<Node> {
    nodes.into_iter().filter_map(|n| {
        let Node::Element(mut e) = n else { return Some(n) };
        if !TAGS.contains(&e.tag.as_str()) {
            return None;
        }
        e.attributes = e.attributes.into_iter().filter_map(|(name, v)| Some((name, safe_attribute(&e.tag, name, v)?))).collect();
        if e.tag == "a" {
            e.attributes.push(("rel", Attribute::List(["ugc", "nofollow", "noopener"].map(str::to_owned).to_vec())));
        }
        e.children = sanitize(e.children);
        Some(Node::Element(e))
    }).collect()
}

fn safe_attribute(tag: &str, name: &str, v: Attribute) -> Option<Attribute> {
    let prefixed = |s: String| PREFIX.to_owned() + &s;
    Some(match (name, v) {
        ("href", Attribute::Text(url)) => Attribute::Text(Some(url).filter(|u| safe_link(u))?),
        ("id", Attribute::Text(id)) => Attribute::Text(prefixed(id)),
        ("aria-describedby", Attribute::List(ids)) => Attribute::List(ids.into_iter().map(prefixed).collect()),
        // A list that loses every entry stays, empty.
        ("class", Attribute::List(names)) => Attribute::List(names.into_iter().filter(|c| match tag {
            "code" => c.strip_prefix("language-").is_some_and(|l| l.starts_with(|c| !matches!(c, '\n' | '\r' | '\u{2028}' | '\u{2029}'))),
            "a" => c == "data-footnote-backref",
            "h2" => c == "sr-only",
            "li" => c == "task-list-item",
            "ol" | "ul" => c == "contains-task-list",
            "section" => c == "footnotes",
            _ => false,
        }).collect()),
        ("title" | "start" | "align" | "aria-label" | "data-footnote-ref" | "data-footnote-backref" | "data-footnotes", v) => v,
        _ => return None,
    })
}

/// A relative URL, or one of the three schemes. Case counts.
fn safe_link(url: &str) -> bool {
    let Some(colon) = url.find(':') else { return true };
    url.find(['/', '?', '#']).is_some_and(|i| i < colon) || matches!(&url[..colon], "http" | "https" | "mailto")
}

// ---- rehype-stringify --------------------------------------------------------------------------------------------------------

fn write_all(nodes: &[Node], out: &mut String) {
    for n in nodes {
        let e = match n {
            Node::Text(t) => { escape(t, &['<', '&'], out); continue }
            Node::Element(e) => e,
        };
        out.push('<');
        out.push_str(&e.tag);
        for (name, v) in &e.attributes {
            out.push(' ');
            out.push_str(name);
            let list;
            let value = match v { Attribute::Set => continue, Attribute::Text(s) => s, Attribute::List(l) => { list = l.join(" "); js::trim(&list) } };
            out.push_str("=\"");
            escape(value, &['\0', '"', '&', '\'', '`'], out);
            out.push('"');
        }
        out.push('>');
        write_all(&e.children, out);
        if !matches!(e.tag.as_str(), "br" | "hr") {
            out.push_str("</");
            out.push_str(&e.tag);
            out.push('>');
        }
    }
}

fn escape(s: &str, these: &[char], out: &mut String) {
    for c in s.chars() {
        if these.contains(&c) { out.push_str(&format!("&#x{:X};", c as u32)) } else { out.push(c) }
    }
}

#[cfg(test)]
mod tests {
    use super::render_markdown;

    /// Each answer is the one of render.ts under Bun.
    #[test]
    fn as_remark() {
        for (md, html) in [
            ("**a** <script>x</script> [l](javascript:1) [m](HTTPS://x) ![i](http://x)", "<p><strong>a</strong> x <a rel=\"ugc nofollow noopener\">l</a> <a rel=\"ugc nofollow noopener\">m</a> </p>"),
            ("mailto:a@b.co www.x.y/a_(b).", "<p>mailto:<a href=\"mailto:a@b.co\" rel=\"ugc nofollow noopener\">a@b.co</a> <a href=\"http://www.x.y/a_(b)\" rel=\"ugc nofollow noopener\">www.x.y/a_(b)</a>.</p>"),
            ("- [x] a\n- b\n  - c\n  d", "<ul class=\"contains-task-list\">\n<li class=\"task-list-item\"> a</li>\n<li>b\n<ul>\n<li>c\nd</li>\n</ul>\n</li>\n</ul>"),
            ("a[^1]\n\n[^1]: b", "<p>a<sup><a href=\"#user-content-fn-1\" id=\"ugc-user-content-fnref-1\" data-footnote-ref aria-describedby=\"ugc-footnote-label\" rel=\"ugc nofollow noopener\">1</a></sup></p>\n<section data-footnotes class=\"footnotes\"><h2 class=\"sr-only\" id=\"ugc-footnote-label\">Footnotes</h2>\n<ol>\n<li id=\"ugc-user-content-fn-1\">\n<p>b <a href=\"#user-content-fnref-1\" data-footnote-backref=\"\" aria-label=\"Back to reference 1\" class=\"data-footnote-backref\" rel=\"ugc nofollow noopener\">↩</a></p>\n</li>\n</ol>\n</section>"),
            ("|a|b|\n|-|:-:|\n|1|", "<table>\n<thead>\n<tr>\n<th>a</th>\n<th align=\"center\">b</th>\n</tr>\n</thead>\n<tbody>\n<tr>\n<td>1</td>\n<td align=\"center\"></td>\n</tr>\n</tbody>\n</table>"),
        ] {
            assert_eq!(render_markdown(md).unwrap(), html);
        }
    }
}
