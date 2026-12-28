// Read-only replay of completed physical writes. No operation is sent to Python.
export default function render({parentElement: root, data}) {
    const {drives, labels, level, action, events, sources, selected} = data;
    const rebuilding = action === "Rebuild";
    root.innerHTML = `
    <style>
      .panel {font:14px system-ui;color:#1c3754}
      .rack {display:grid;grid-template-columns:repeat(${drives.length},minmax(102px,1fr));
             gap:10px;max-height:294px;overflow:auto;padding:2px}
      .drive {background:white;border:1px solid #d5dfeb;border-radius:10px;text-align:center;padding:0 8px 8px}
      .selected {border-color:#205ccc}
      .drive header {position:sticky;top:0;background:white;padding:9px 0 6px;z-index:1}
      header span {display:block;color:#087956;font-weight:600;font-size:12px;margin-top:2px}
      .failed {border-color:#e29c9c}
      .failed span {color:#b42318}
      .waiting span {color:#995311}
      .slot {background:#dbeafe;color:#174ea6;margin-top:5px;border-radius:5px;padding:6px 2px;
             font-variant-numeric:tabular-nums;font-weight:600;font-size:13px}
      .parity {background:#eee5ff;color:#6632a0}
      .empty {background:#eff3f7;color:#677a92;font-weight:400}
      .failed .slot {background:#fde7e7;color:#a92121}
      .source {box-shadow:inset 0 0 0 2px #08966e}
      .dest {box-shadow:inset 0 0 0 2px #e2871a;background:#fff0cc;color:#80450d}
      .legend {font-size:13px;color:#526681;display:flex;gap:16px;flex-wrap:wrap;margin:9px 2px 0}
      .controls {display:flex;gap:12px;align-items:center;margin:0 0 9px;flex-wrap:wrap}
      progress {accent-color:#138565;flex:1;min-width:65px;height:10px}
      button {color:#205ccc;border:1px solid #cad8ea;border-radius:7px;background:white;
              font:inherit;padding:5px 10px;cursor:pointer}
      button:hover {border-color:#205ccc}
      .note {margin:0 0 10px;color:#365779}
    </style>
    <div class="panel">
      <div class="replay"><div class="controls"><b></b><progress></progress>
        <button type="button">Show complete result</button></div><div class="note"></div></div>
      <div class="rack"></div>
      <div class="legend"><span style="color:#205ccc">■ Data</span>
        ${level==="RAID 5" ? '<span style="color:#6632a0">■ Parity</span>' : ''}
        <span>□ Empty</span><span style="color:#087956">□ Read source</span>
        <span style="color:#995311">□ Write destination</span><span style="color:#b42318">■ Offline</span>
      </div>
    </div>`;
    const get = selector => root.querySelector(selector);
    const rack = get(".rack");
    const replay = get(".replay");
    const progress = get("progress");
    let timer, cursor = 0;
    const before = data.before.map(d => d.blocks && d.blocks.slice());
    const total = events.length;
    function paint(rows, reads, event) {
        const offset = rack.scrollTop;
        const horizontal = rack.scrollLeft;
        rack.innerHTML = rows.map((drive, i) => {
            const writing = event && rebuilding && i === event.drive;
            const state = drive.failed ? "Failed" : writing ? "Rebuild replay" :
                drive.needs_rebuild ? "Needs rebuild" : "Healthy";
            const style = drive.failed ? "failed" : drive.needs_rebuild || writing ? "waiting" : "";
            const cells = labels[i].map((label, j) => {
                const value = event ? before[i]?.[j] : drive.blocks?.[j];
                const kind = value == null ? "empty" : label.startsWith("P") ? "parity" : "";
                const text = drive.failed ? "Offline" : value == null ? "Empty" : label + " · " + value;
                const focus = event && i===event.drive && j===event.slot ? "dest" :
                    reads.some(([d,s]) => i===d && j===s) ? "source" : "";
                return `<div class="slot ${kind} ${focus}" title="Slot ${j+1} · ${text}">${text}</div>`;
            });
            return `<div class="drive ${style} ${selected===i ? 'selected' : ''}">
                <header><b>Drive ${i+1}</b><span>${state}</span></header>${cells.join("")}</div>`;
        }).join("");
        rack.scrollTop = offset;
        rack.scrollLeft = horizontal;
        const focus = get(".dest") || get(".source");
        if (focus) {
            const y = focus.getBoundingClientRect().top - rack.getBoundingClientRect().top;
            const x = focus.getBoundingClientRect().left - rack.getBoundingClientRect().left;
            if (x < 0 || x + focus.offsetWidth > rack.clientWidth) rack.scrollLeft += x - 12;
            if (y < 56 || y > rack.clientHeight - 36) rack.scrollTop += y - 100;
        }
    }
    function finish() {
        clearTimeout(timer);
        replay.hidden = true;
        paint(drives, sources, null);
    }
    function next() {
        if (cursor === total) return finish();
        const event = events[cursor++];
        const {drive,slot,value,sources:reads} = event;
        before[drive][slot] = value;
        const label = labels[drive][slot];
        const place = `${label} on Drive ${drive+1}`;
        const operation = rebuilding ? "Rebuild" : label.startsWith("P") ? "Update parity" :
            level === "RAID 1" ? "Mirror" : "Stripe";
        const terms = reads.map(([, ,v]) => v ?? 0).join(" XOR ");
        get(".note").textContent = rebuilding && level === "RAID 1"
            ? `Copy ${label} from Drive ${reads[0][0]+1} to Drive ${drive+1} · ${value}`
            : `${operation} · ${place} · ${terms ? terms + " = " : ""}${value}`;
        get(".controls b").textContent = `${action} replay · ${cursor} / ${total}`;
        progress.max = total;
        progress.value = cursor;
        paint(drives, reads, event);
        timer = setTimeout(next, Math.min(560, 5200/total));
    }
    get("button").onclick = finish;
    if (total) next(); else finish();
    return () => clearTimeout(timer);
}
