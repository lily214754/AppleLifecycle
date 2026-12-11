// Corrections from the 2026-12-10 citation check (every source the portal shows was opened and read).
// Applied LAST, to what the stage endpoint would otherwise serve:
//   - a source whose link is broken, is not a link, or whose page does not contain the item is removed;
//   - an item with no valid source left is hidden (it is listed in the data file, so it can come back);
//   - an item whose text said more than its sources is shown with rewritten text that only says what they say.
// A card keeps the sources of the items it still shows; a card with no item left is not shown.
// Data: app/data/citationCorrections.json (built from the check, not hand-edited).
//   - a source name that names something other than what its link opens is replaced (source_names).
const data = require('../data/citationCorrections.json');

const norm = s => String(s || '').replace(/\s+/g, ' ').trim().toLowerCase();
const itemKey = (stage, item) => [stage, item.subsection, item.summary, item.description].map(norm).join('|');
const refKey = ref => `${norm(ref.link)}|${norm(ref.page_number)}`;

const byItem = new Map(Object.entries(data.items || {}));

function correctItem(stage, item) {
    const fix = byItem.get(itemKey(stage, item));
    if (!fix) return item;
    if (fix.hide) return null;
    const drop = new Set(fix.drop_refs || []);
    const references = (item.references || []).filter(ref => !drop.has(refKey(ref)));
    if (!references.length) return null;
    const out = { ...item, references };
    if (fix.summary !== undefined) out.summary = fix.summary;
    if (fix.description !== undefined) out.description = fix.description;
    return out;
}

// "What this page covers" notes the page does not support: hidden for that one source page.
const badNotes = new Set(data.bad_notes || []);
const coverText = (ref, item) => {
    const note = String(ref.note || '').split(' — ').slice(1).join(' — ').trim();
    const page = String(ref.page_number || '').trim();
    const descriptive = /[a-z]{4,}/i.test(page.replace(/^(p\.|pp\.|page)\s*/i, ''));
    return note || (descriptive ? '' : (item.page_summary || ''));
};
const markNotes = item => ({ ...item, references: (item.references || []).map(ref => {
    const t = coverText(ref, item);
    return t && badNotes.has(`${norm(ref.link)}|${norm(ref.page_number)}|${norm(t)}`) ? { ...ref, hide_cover_note: true } : ref;
}) });
// Card headlines the cited pages do not support: replaced by a checked rewrite.
const headlines = new Map(Object.entries(data.headlines || {}));
const headKey = (stage, op) => [stage, op.section, op.subsection, op.summary].map(norm).join('|');

// Source names that do not name what their link opens (checked 2026-12-11): the link is kept, the name shown
// becomes the name the linked page gives itself. Keyed by link + old name, so a name stays where it is right.
const sourceNames = new Map(Object.entries(data.source_names || {}));
const renameRef = ref => {
    if (!ref || !ref.link) return ref;
    const to = sourceNames.get(`${norm(ref.link)}|${norm(ref.third_party_database)}`);
    return to ? { ...ref, third_party_database: to } : ref;
};
const renameRefs = obj => (Array.isArray(obj.references) ? { ...obj, references: obj.references.map(renameRef) } : obj);

function applyCitationCorrections(stage, ops) {
    return correctOps(stage, ops).map(op => {
        const o = renameRefs(op);
        return Array.isArray(o.items) ? { ...o, items: o.items.map(renameRefs) } : o;
    });
}

function correctOps(stage, ops) {
    const out = [];
    for (const op of ops || []) {
        if (!Array.isArray(op.items)) { out.push(op); continue; }
        const items = op.items.map(item => correctItem(stage, item)).filter(Boolean).map(markNotes);
        if (!items.length) continue;
        const seen = new Set();
        const references = [];
        for (const ref of items.flatMap(item => item.references || [])) {
            const id = JSON.stringify(ref);
            if (!seen.has(id)) { seen.add(id); references.push(ref); }
        }
        const head = headlines.get(headKey(stage, op));
        out.push({ ...op, ...(head !== undefined ? { summary: head } : {}), items, references });
    }
    return out;
}

module.exports = { applyCitationCorrections, itemKey, refKey };
