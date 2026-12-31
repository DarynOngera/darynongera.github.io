(function () {
    var root = document.getElementById('now-log');
    if (!root) return;

    var source = root.getAttribute('data-source') || '../now.md';

    function escapeHtml(value) {
        return String(value)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function safeHref(href) {
        var trimmed = String(href || '').trim();
        if (/^(https?:|mailto:|\/|\.\.\/|\.\/)/i.test(trimmed)) return trimmed;
        return '';
    }

    function inline(text) {
        var escaped = escapeHtml(text);
        escaped = escaped.replace(/\[([^\]]+)\]\(([^)]+)\)/g, function (_, label, href) {
            var safe = safeHref(href.replace(/&amp;/g, '&'));
            if (!safe) return label;
            return '<a href="' + escapeHtml(safe) + '">' + label + '</a>';
        });
        escaped = escaped.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
        return escaped;
    }

    function renderBlocks(lines) {
        var html = '';
        var listOpen = false;

        function closeList() {
            if (listOpen) {
                html += '</ul>';
                listOpen = false;
            }
        }

        lines.forEach(function (line) {
            var trimmed = line.trim();
            if (!trimmed) {
                closeList();
                return;
            }
            if (/^[-*]\s+/.test(trimmed)) {
                if (!listOpen) {
                    html += '<ul>';
                    listOpen = true;
                }
                html += '<li>' + inline(trimmed.replace(/^[-*]\s+/, '')) + '</li>';
                return;
            }
            closeList();
            html += '<p>' + inline(trimmed) + '</p>';
        });

        closeList();
        return html;
    }

    function parseEntries(markdown) {
        var cleaned = markdown.replace(/<!--[\s\S]*?-->/g, '');
        var lines = cleaned.split(/\r?\n/);
        var entries = [];
        var current = null;

        lines.forEach(function (line) {
            var heading = line.match(/^##\s+(.+)$/);
            if (heading) {
                if (current) entries.push(current);
                current = { date: heading[1].trim(), lines: [] };
                return;
            }
            if (!current) return;
            if (/^#\s+/.test(line)) return;
            current.lines.push(line);
        });

        if (current) entries.push(current);
        return entries;
    }

    function render(entries) {
        if (!entries.length) {
            root.innerHTML = '<p class="now-note">No entries yet. <a href="' + escapeHtml(source) + '">Open now.md</a>.</p>';
            return;
        }

        root.innerHTML = entries.map(function (entry, index) {
            var kind = index === 0 ? 'now-entry now-entry-latest' : 'now-entry now-entry-archive';
            return (
                '<article class="' + kind + '">' +
                    '<h2 class="now-date">' + escapeHtml(entry.date) + '</h2>' +
                    '<div class="now-body">' + renderBlocks(entry.lines) + '</div>' +
                '</article>'
            );
        }).join('');
    }

    fetch(source, { credentials: 'same-origin' })
        .then(function (response) {
            if (!response.ok) throw new Error('now.md missing');
            return response.text();
        })
        .then(function (markdown) {
            render(parseEntries(markdown));
        })
        .catch(function () {
            root.innerHTML = '<p class="now-note">The notebook could not be loaded. <a href="' + escapeHtml(source) + '">Read now.md</a>.</p>';
        });
})();
