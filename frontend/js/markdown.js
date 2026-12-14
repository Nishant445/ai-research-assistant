
"use strict";

function appendInlineMarkdown(element, text) {

    const pattern = /(\*\*[^*\n]+\*\*|\*[^*\n]+\*|`[^`\n]+`)/g;

    let lastIndex = 0;

    for (const match of text.matchAll(pattern)) {

        element.appendChild(
            document.createTextNode(
                text.slice(lastIndex, match.index)
            )
        );

        const token = match[0];

        let node;

        if (token.startsWith("**")) {

            node = document.createElement("strong");
            node.textContent = token.slice(2, -2);

        } else if (token.startsWith("`")) {

            node = document.createElement("code");
            node.textContent = token.slice(1, -1);

        } else {

            node = document.createElement("em");
            node.textContent = token.slice(1, -1);

        }

        element.appendChild(node);

        lastIndex = match.index + token.length;

    }

    element.appendChild(
        document.createTextNode(text.slice(lastIndex))
    );

}


function renderMarkdown(markdown) {

    const container = document.createElement("div");

    container.className = "markdown-body";

    const lines = String(markdown ?? "").split(/\r?\n/);

    let activeList = null;
    let activeListType = null;

    for (const rawLine of lines) {

        const line = rawLine.trim();

        if (!line) {

            activeList = null;
            activeListType = null;

            continue;

        }

        const heading = line.match(/^(#{1,6})\s+(.+)$/);

        if (heading) {

            activeList = null;
            activeListType = null;

            const level = heading[1].length;

            const node = document.createElement(
                `h${level}`
            );

            appendInlineMarkdown(node, heading[2]);

            container.appendChild(node);

            continue;

        }

        const unordered = line.match(/^[-*+]\s+(.+)$/);

        const ordered = line.match(/^\d+\.\s+(.+)$/);

        if (unordered || ordered) {

            const listType = unordered ? "ul" : "ol";

            if (!activeList || activeListType !== listType) {

                activeList = document.createElement(listType);

                activeListType = listType;

                container.appendChild(activeList);

            }

            const item = document.createElement("li");

            appendInlineMarkdown(
                item,
                (unordered || ordered)[1]
            );

            activeList.appendChild(item);

            continue;

        }

        activeList = null;
        activeListType = null;

        if (/^(-{3,}|\*{3,})$/.test(line)) {

            container.appendChild(
                document.createElement("hr")
            );

            continue;

        }

        const paragraph = document.createElement("p");

        appendInlineMarkdown(paragraph, line);

        container.appendChild(paragraph);

    }

    return container;

}
