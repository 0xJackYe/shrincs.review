import { unified } from "unified";
import remarkParse from "remark-parse";
import remarkGfm from "remark-gfm";
import remarkRehype from "remark-rehype";
import rehypeSanitize, { defaultSchema } from "rehype-sanitize";
import rehypeStringify from "rehype-stringify";
import type { Root, Element } from "hast";

// Non-MDX, sanitised CommonMark/GFM pipeline for contributor content (REQ-579, 03 §2.3 A).
// Raw HTML in the source is dropped (remark-rehype without allowDangerousHtml), then the HAST is sanitised.

const schema = {
  ...defaultSchema,
  clobberPrefix: "ugc-",
  protocols: { ...defaultSchema.protocols, href: ["http", "https", "mailto"], src: ["https"], cite: ["http", "https"] },
  tagNames: (defaultSchema.tagNames ?? []).filter((t) => t !== "img" && t !== "input" && t !== "picture" && t !== "source"),
};

function relUgc() {
  return (tree: Root) => {
    const visit = (node: Root | Element) => {
      for (const child of node.children) {
        if (child.type !== "element") continue;
        if (child.tagName === "a") {
          child.properties = { ...child.properties, rel: ["ugc", "nofollow", "noopener"] };
        }
        visit(child);
      }
    };
    visit(tree);
  };
}

const processor = unified()
  .use(remarkParse)
  .use(remarkGfm)
  .use(remarkRehype, { allowDangerousHtml: false })
  .use(rehypeSanitize, schema)
  .use(relUgc)
  .use(rehypeStringify);

/** Render untrusted Markdown to safe HTML. Never use for trusted templates; those are Astro components. */
export function renderMarkdown(md: string): string {
  return String(processor.processSync(md));
}
