// Streamlit supplies the current position and the remaining part of ONE move.
// Only interpolate the drawing. Python owns time, event changes and services.
export default function render({parentElement, data}) {
    const {completed, count, baseDistance, maximum, initial, position, origin, target, remaining, markers} = data;
    const pct = n => 100 * n / Math.max(1, maximum) + "%";
    const ticks = [];
    const intervals = Math.min(8, maximum);
    for (let i = 0; i <= intervals; i++) {
        const n = Math.round(maximum * i / (intervals || 1));
        ticks.push(`<span class="tick" style="left:${pct(n)}">${n}</span>`);
    }
    const dots = markers.map(([n, pending, done]) => {
        const title = `Cylinder ${n} · ${pending} outstanding · ${done} completed`;
        const dot = (count, color, top) => count
            ? `<i title="${title}" style="left:${pct(n)};background:${color};top:${top}px"></i>` : "";
        return dot(pending,"#2563d9",42) + dot(done,"#0d9466",66);
    });
    const way = target > origin ? "Increasing →" : target < origin ? "← Decreasing" : "Stationary";
    parentElement.innerHTML = `
    <style>
        .stats {display:grid;grid-template-columns:repeat(4,1fr);gap:12px;font:14px system-ui;color:#29425e}
        .stats div {background:white;border:1px solid #d9e2ee;border-radius:10px;padding:9px 14px}
        .stats b {display:block;font-size:22px;font-weight:600;color:#152944;margin-top:4px}
        .stats div:first-child b {color:#b84a08}
        .stats div:nth-child(2) b {color:#087956}
        progress {display:block;appearance:none;width:100%;height:7px;margin:14px 0 18px}
        progress::-webkit-progress-bar {background:#dde6f1;border-radius:5px}
        progress::-webkit-progress-value {background:#0d9466;border-radius:5px}
        @media(max-width:660px) {.stats {grid-template-columns:repeat(2,1fr)}}
        .line {position:relative;margin:0 32px;height:122px;font:13px system-ui;color:#506581}
        .line > * {position:absolute}
        .rail,.travel {height:5px;top:57px;border-radius:4px}
        .rail {width:100%;background:#d5dfeb}
        .travel {background:#f39439}
        .line i,.tick,.head {transform:translateX(-50%)}
        .line i {width:10px;height:10px;border-radius:100%;box-shadow:0 0 0 1px white}
        .tick {top:89px}
        .tick:before {content:"";display:block;margin:0 auto 4px;background:#9aacc1;width:1px;height:7px}
        .start {border-left:2px dashed #708399;top:32px;height:51px}
        .head {top:2px;text-align:center;background:#b84a08;color:white;padding:4px 9px;
               border-radius:6px;font-weight:650;font-variant-numeric:tabular-nums;pointer-events:none}
        .head:before {content:"";position:absolute;left:50%;top:100%;height:30px;border-left:2px solid #e87518}
        .head:after {content:"";position:absolute;left:50%;top:50px;transform:translateX(-44%);
                     width:14px;height:14px;background:#f58220;border:2px solid white;border-radius:50%}
        .legend {display:flex;gap:18px;align-items:center;flex-wrap:wrap;color:#506581;font:13px system-ui}
        .legend b {margin-right:auto;color:#193452}
    </style>
    <div class="stats">
        <div>Current cylinder<b class="current"></b></div>
        <div>Completed requests<b>${completed} / ${count}</b></div>
        <div title="Includes the active request">Pending requests<b>${count - completed}</b></div>
        <div>Movement (cylinders)<b class="distance"></b></div>
    </div>
    <progress aria-label="Requests completed" max="1" value="${count ? completed / count : 1}"></progress>
    <div class="line">
        <div class="rail"></div>${ticks.join("")}
        <div class="start" title="Start at ${initial}" style="left:${pct(initial)}"></div>
        <div class="travel"></div>${dots.join("")}
        <div class="head"></div>
    </div>
    <div class="legend"><b>${way}</b><span>┊ Start ${initial}</span>
        <span><strong style="color:#2563d9">●</strong> Pending</span>
        <span><strong style="color:#0d9466">●</strong> Completed</span>
        <span><strong style="color:#e87518">●</strong> Head</span></div>`;
    const head = parentElement.querySelector(".head");
    const travel = parentElement.querySelector(".travel");
    const current = parentElement.querySelector(".current");
    const distance = parentElement.querySelector(".distance");
    const start = performance.now();
    let frame;
    function draw(now) {
        const progress = remaining ? Math.min(1, (now - start) / remaining) : 0;
        const n = position + (target - position) * progress;
        head.style.left = pct(n);
        head.textContent = current.textContent = Math.round(n);
        distance.textContent = (baseDistance + Math.abs(Math.round(n) - origin)).toLocaleString();
        travel.style.left = pct(Math.min(origin, n));
        travel.style.width = pct(Math.abs(n - origin));
        if (remaining && progress < 1 && head.isConnected)
            frame = requestAnimationFrame(draw);
    }
    draw(start);
    return () => cancelAnimationFrame(frame);
}
