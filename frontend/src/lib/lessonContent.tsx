import { CodeBlock } from "@/components/ui/CodeBlock";

export interface LessonStep {
  title: string;
  body: string;
}

/** Escape raw text before it becomes HTML. Lesson content is trusted text, never markup. */
function escapeHtml(s: string): string {
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function inline(text: string): string {
  let out = escapeHtml(text);
  out = out.replace(/`([^`]+)`/g, "<code>$1</code>");
  out = out.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  out = out.replace(/\*(.+?)\*/g, "<em>$1</em>");
  out = out.replace(
    /\[([^\]]+)\]\((https?:\/\/[^\s)]+|\/[^\s)]*)\)/g,
    '<a href="$2" rel="noopener noreferrer" target="_blank">$1</a>'
  );
  return out;
}

function block(line: string): string {
  const trimmed = line.trimStart();
  if (trimmed.startsWith("#### ")) return `<h4>${inline(trimmed.slice(5))}</h4>`;
  if (trimmed.startsWith("### ")) return `<h3>${inline(trimmed.slice(4))}</h3>`;
  if (trimmed.startsWith("## ")) return `<h2>${inline(trimmed.slice(3))}</h2>`;
  if (trimmed.startsWith("# ")) return `<h1>${inline(trimmed.slice(2))}</h1>`;
  if (trimmed.startsWith("> ")) return `<blockquote>${inline(trimmed.slice(2))}</blockquote>`;
  if (trimmed === "---") return "<hr>";
  return `<p>${inline(trimmed)}</p>`;
}

/** Small markdown renderer: headings, lists, quotes, rules and GFM pipe tables. */
export function renderMarkdown(md: string): string {
  const lines = md.split("\n");
  const out: string[] = [];
  let listType: "ul" | "ol" | null = null;

  const closeList = () => {
    if (listType) {
      out.push(`</${listType}>`);
      listType = null;
    }
  };

  const splitRow = (row: string) =>
    row.replace(/^\s*\|/, "").replace(/\|\s*$/, "").split("|").map((cell) => cell.trim());

  const isSeparator = (row: string) =>
    /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/.test(row);

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trimEnd();
    // GFM pipe table: a header row followed by a |---|---| separator row.
    if (line.trim().startsWith("|") && i + 1 < lines.length && isSeparator(lines[i + 1])) {
      closeList();
      const header = splitRow(line.trim());
      const body: string[][] = [];
      let j = i + 2;
      while (j < lines.length && lines[j].trim().startsWith("|")) {
        body.push(splitRow(lines[j].trim()));
        j++;
      }
      out.push(
        '<div class="overflow-x-auto"><table><thead><tr>' +
          header.map((cell) => `<th>${inline(cell)}</th>`).join("") +
          "</tr></thead><tbody>" +
          body.map((row) => `<tr>${row.map((cell) => `<td>${inline(cell)}</td>`).join("")}</tr>`).join("") +
          "</tbody></table></div>"
      );
      i = j - 1;
      continue;
    }
    if (line.startsWith("- ")) {
      if (listType !== "ul") {
        closeList();
        out.push("<ul>");
        listType = "ul";
      }
      out.push(`<li>${inline(line.slice(2))}</li>`);
    } else if (/^\d+\.\s+/.test(line)) {
      if (listType !== "ol") {
        closeList();
        out.push("<ol>");
        listType = "ol";
      }
      out.push(`<li>${inline(line.replace(/^\d+\.\s+/, ""))}</li>`);
    } else if (line.trim() === "") {
      closeList();
    } else {
      closeList();
      out.push(block(line));
    }
  }
  closeList();
  return out.join("\n");
}

/**
 * Split lesson markdown into readable steps at H2 headings. Returns guided=false
 * when the lesson has fewer than two sections, so the caller shows it as one page.
 */
export function splitLessonSteps(content: string): { steps: LessonStep[]; guided: boolean } {
  const body = content.replace(/^\s*#\s+[^\n]*\n/, "").trim();
  const lines = body.split("\n");
  let inFence = false;
  const parts: { title: string; lines: string[] }[] = [];
  let current: { title: string; lines: string[] } | null = null;

  for (const line of lines) {
    if (/^\s*```/.test(line)) inFence = !inFence;
    if (!inFence && /^##\s+/.test(line)) {
      current = { title: line.replace(/^##\s+/, "").trim(), lines: [line] };
      parts.push(current);
      continue;
    }
    if (!current) {
      current = { title: "Overview", lines: [] };
      parts.push(current);
    }
    current.lines.push(line);
  }

  const steps = parts
    .map((part) => ({ title: part.title, body: part.lines.join("\n").trim() }))
    .filter((part) => part.body.length > 0);
  return { steps, guided: steps.length >= 2 };
}

/** Render one chunk of markdown (no code fences expected). */
export function MarkdownBlock({ markdown }: { markdown: string }) {
  return <div className="prose-lesson" dangerouslySetInnerHTML={{ __html: renderMarkdown(markdown) }} />;
}

/** Render a full lesson body: fenced code becomes a highlighted block, text becomes prose. */
export function renderLessonContent(content: string) {
  const body = content.replace(/^\s*#\s+[^\n]*\n/, "");
  const parts = body.split(/(```[\s\S]*?```)/g);
  return parts.map((part, i) => {
    if (part.startsWith("```")) {
      const lines = part.split("\n");
      const lang = lines[0].replace("```", "").trim() || "python";
      const code = lines.slice(1, -1).join("\n");
      return <CodeBlock key={i} code={code} language={lang} className="my-6" />;
    }
    return <MarkdownBlock key={i} markdown={part} />;
  });
}
